"""Pure checks on generated plans and trace provenance."""
from __future__ import annotations
import math
import re, json
from decimal import Decimal
from .tests_design import asks_for_test,condition_allows_test,held_fixed as required_test_holds

def verify_quoted_numbers(text,evidence):
    """Reject generated claims containing numeric tokens absent from supplied evidence."""
    def tokens(value):
        return {x.replace(',','').replace('$','').replace('%','') for x in re.findall(r'(?<![\w])\$?\d[\d,]*(?:\.\d+)?%?(?![\w])',value)}
    allowed=tokens(json.dumps(evidence,ensure_ascii=False,sort_keys=True))
    quoted=tokens(text or '')
    return {'passed':quoted<=allowed,'unverified_numbers':sorted(quoted-allowed)}

def check(plan,req,scopes,trace=None,context=None):
    errors=[]; budget=float(req['budget_usd'] or 0); allocations=plan.get('allocations',[])
    total=Decimal('0')
    for x in allocations:total+=Decimal(str(x['allocation_usd']))
    if total+Decimal(str(plan.get('unallocated',-1)))!=Decimal(str(req['budget_usd'] or 0)): errors.append('budget_arithmetic')
    if sum(float(x['allocation_usd']) for x in allocations)>budget+.001: errors.append('budget_overrun')
    own={x['scope_id']:x for x in scopes}
    bypair={(x.get('ad_variant_id'),x.get('scope',{}).get('scope_id')):x for x in plan.get('metrics',[])}
    byscope={}
    for a in allocations:
        s=own.get(a.get('scope',{}).get('scope_id'))
        if s is None: errors.append('foreign_scope'); continue
        if s.get('eligible')!=1: errors.append('ineligible_scope')
        scope_cap=s.get('max_spend_usd')
        if scope_cap is not None and float(a.get('allocation_usd',0))>float(scope_cap)+.001: errors.append('scope_cap')
        sid=s['scope_id']; byscope[sid]=byscope.get(sid,0)+float(a.get('allocation_usd',0))
        m=bypair.get((a.get('ad_variant_id'),sid))
        if m is None: errors.append('funded_pair_missing_metrics')
        elif float(a.get('allocation_usd',0))>float(m.get('allocation_cap_usd') or 0)+.001: errors.append('ad_cap_or_capacity')
        elif m.get('secondary',{}).get('meets_limit') is not True: errors.append('funded_secondary_not_passed')
    for sid,total in byscope.items():
        scope_cap=own[sid].get('max_spend_usd')
        if scope_cap is not None and total>float(scope_cap)+.001:errors.append('aggregate_scope_cap')
    for m in plan.get('metrics',[]):
        sec=m.get('secondary',{}); value=sec.get('value'); op=sec.get('operator'); lim=sec.get('limit')
        if value is None and sec.get('meets_limit') is not None: errors.append('unknown_secondary_falsely_decided')
        if value is not None and sec.get('meets_limit') is True and not ((value<=lim) if op=='<=' else (value>=lim)): errors.append('secondary_breach')
    cited={x.get('source_id') for x in plan.get('evidence',[])}
    if trace is not None:
        retrieved={v for c in trace.get('calls',[]) for v in c.get('returned_ids',[])}
        if any(x not in retrieved for x in cited):errors.append('untraced_citation')
        for card in plan.get('extras',{}).get('cards',[]):
            if any(x not in retrieved for x in card.get('evidence',[])):errors.append('untraced_card_evidence')
        own_ids={x['scope_id'] for x in scopes}
        for c in trace.get('calls',[]):
            for v in c.get('returned_ids',[]):
                if str(v).startswith('scope_') and v not in own_ids: errors.append('scope_leak')
            for r in c.get('returned_records',[]):
                if c['tool']=='query_performance' and r.get('scope_id')!=c['arguments'].get('scope_id'):errors.append('scope_leak')
                if c['tool']=='get_outcome_and_secondary' and r.get('delivery_id')!=c['arguments'].get('delivery_id'):errors.append('delivery_join_mismatch')
                if r.get('reported_on') and r['reported_on'][:10]>req['as_of'][:10]:errors.append('post_as_of_retrieval')
    for c in plan.get('extras',{}).get('cards',[]):
        if not c.get('evidence'):errors.append('card_without_evidence')
    checks=plan.get('extras',{}).get('consistency_checks',[]); tiers=plan.get('extras',{}).get('risk_tiers',[])
    for a in allocations:
        k=(a['ad_variant_id'],a['scope']['scope_id'])
        if not any(c.get('ad_id')==k[0] and c.get('scope_id')==k[1] for c in checks):errors.append('missing_creative_consistency_record')
        if not any(t.get('ad_variant_id')==k[0] and t.get('scope_id')==k[1] for t in tiers):errors.append('missing_risk_tier')
    if len(plan.get('extras',{}).get('baselines',[]))<3:errors.append('missing_baselines')
    proposed=[c for c in plan.get('comparisons',[]) if c.get('status')=='proposed']
    if asks_for_test(req.get('question','')) and condition_allows_test(req,plan.get('metrics',[])) and not proposed:
        errors.append('proposed_test_missing')
    for c in proposed:
        arms=c.get('arms')
        if not isinstance(arms,list) or len(arms)!=2 or not all(isinstance(x,str) and x.strip() for x in arms):errors.append('proposed_test_arms_count_or_empty')
        aid=c.get('basis_ad_id')
        if not aid or not isinstance(arms,list) or len(arms)!=2 or arms[0]!=f'{aid} current' or not arms[1].startswith(f'{aid} + '):errors.append('proposed_test_arms_not_concrete_ad')
        varied=c.get('varied'); element=c.get('creative_element')
        if not isinstance(varied,list) or len(varied)!=1 or not varied[0] or varied[0]!=element or str(element).casefold() in {'one creative element','creative element','test element'}:errors.append('proposed_test_not_exactly_one_concrete_element')
        if not c.get('evidence_ref') or len(str(c.get('evidence_detail') or '').strip())<8:errors.append('proposed_test_missing_creative_evidence_citation')
        holds=c.get('held_fixed') or []; required=required_test_holds(req.get('question',''))
        if not all(x in holds for x in required):errors.append('proposed_test_missing_question_held_fixed_item')
        primary=c.get('primary_rule') or {}; rule=c.get('decision_rule') or ''
        if primary.get('current_best') is None or primary.get('switch_threshold') is None or not primary.get('metric') or not any(ch.isdigit() for ch in rule) or 'current best' not in rule.casefold():errors.append('proposed_test_primary_metric_or_numeric_switch_missing')
        secondary=c.get('secondary_rule') or {}
        if not secondary.get('metric') or secondary.get('operator') not in ('<=','>=') or secondary.get('limit') is None or str(secondary.get('operator')) not in rule or not re.search(r'\d+(?:\.\d+)?\s*%',rule):errors.append('proposed_test_secondary_metric_or_limit_missing')
        available=round(max(0.0,budget-sum(float(a.get('allocation_usd',0)) for a in allocations)),2)
        if c.get('available_for_test_usd') is None or abs(float(c['available_for_test_usd'])-available)>.001:errors.append('proposed_test_available_budget_incorrect')
        cost=c.get('estimated_cost_usd'); fits=c.get('fits_budget')
        if cost is None and fits is not None:errors.append('proposed_test_unknown_cost_must_not_claim_budget_fit')
        if cost is not None and fits is not (float(cost)<=available):errors.append('proposed_test_cost_budget_fit_mismatch')
        deadline=c.get('fits_deadline')
        if deadline is None and not c.get('timing_note'):errors.append('proposed_test_unknown_timing_missing_note')
        if deadline is not None and (c.get('delivery_days') is None or c.get('reporting_days') is None):errors.append('proposed_test_deadline_claim_without_schedule')
    if context:
        segments=context.get('segments',{})
        for r in plan.get('creative',[]):
            ref=r.get('reference'); sid=r.get('source_id')
            if ref and sid and sid in segments:
                wanted=ref.replace('–','-').replace('—','-'); seg=segments[sid]
                s=f"{int(seg['segment_start_ms'])//60000:02d}:{(int(seg['segment_start_ms'])//1000)%60:02d}"; e=f"{int(seg['segment_end_ms'])//60000:02d}:{(int(seg['segment_end_ms'])//1000)%60:02d}"
                if wanted!=s+'-'+e:errors.append('fabricated_timestamp')
    return sorted(set(errors))

def fault_suite():
    """Small independent fault checks; expected validators are intentionally isolated."""
    checks={}
    base={'allocations':[{'ad_variant_id':'ad_1','scope':{'scope_id':'scope_1'},'allocation_usd':50}],'unallocated':50,'metrics':[{'ad_variant_id':'ad_1','scope':{'scope_id':'scope_1'},'allocation_cap_usd':80,'secondary':{'value':5,'operator':'<=','limit':10,'meets_limit':True}}],'evidence':[],'extras':{'cards':[],'consistency_checks':[{'ad_id':'ad_1','scope_id':'scope_1'}],'risk_tiers':[{'ad_variant_id':'ad_1','scope_id':'scope_1'}],'baselines':[1,2,3]},'creative':[{'ad_variant_id':'ad_1','reference':'00:03-00:05','source_id':'video-segment_1'}],'comparisons':[]}
    req={'budget_usd':100,'as_of':'2026-01-01'}; scopes=[{'scope_id':'scope_1','eligible':1,'max_spend_usd':80}]
    trace={'calls':[{'tool':'get_outcome_and_secondary','arguments':{'delivery_id':'delivery_1'},'returned_ids':['delivery_1','outcome-report_1'],'returned_records':[{'source_id':'outcome-report_1','delivery_id':'delivery_1','reported_on':'2025-12-01'}]}]}
    context={'segments':{'video-segment_1':{'segment_start_ms':3000,'segment_end_ms':5000}}}
    cases=[('post_as_of_report',lambda p,t:t['calls'][0]['returned_records'][0].update(reported_on='2026-01-02')),('swapped_delivery_id',lambda p,t:t['calls'][0]['returned_records'][0].update(delivery_id='delivery_2')),('ineligible_scope',lambda p,t,ss:ss[0].update(eligible=0)),('over_cap',lambda p,t:p['allocations'][0].update(allocation_usd=81)),('secondary_breach',lambda p,t:p['metrics'][0]['secondary'].update(value=12)),('wrong_unallocated',lambda p,t:p.update(unallocated=49)),('fabricated_timestamp',lambda p,t:p['creative'][0].update(reference='00:99-01:00')),('test_cost_counted_in_unallocated',lambda p,t:p.update(unallocated=40))]
    for name,mutate in cases:
        import copy
        p=copy.deepcopy(base); t=copy.deepcopy(trace); ss=copy.deepcopy(scopes)
        if name=='ineligible_scope':mutate(p,t,ss)
        else:mutate(p,t)
        e=check(p,req,ss,t,context)
        checks[name]={'caught':bool(e),'violations':sorted(set(e))}
    return checks
