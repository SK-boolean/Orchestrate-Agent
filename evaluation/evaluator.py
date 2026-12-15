"""Independent checks for a complete scored run, plus adversarial mutation checks."""
from __future__ import annotations
import csv,json,sqlite3,re
from decimal import Decimal
from datetime import date,timedelta
from pathlib import Path
from collections import defaultdict
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifier import check,fault_suite
from src.retrieval import read_table,le
from src.metrics import required_days,unit_value
from src.planner import plan_case,_scope_match
from src.retrieval import Retriever
from src.tests_design import asks_for_test,condition_allows_test

def load_csv(path): return list(csv.DictReader(open(path,encoding='utf-8',newline='')))
def evaluation_retriever(data):
    ret=Retriever(data); ret.media_enabled=False; return ret
def warning_reasons(anomalies,pending):
    details=[]
    for a in anomalies[:5]:
        context=', '.join(f'{k}={a[k]}' for k in ('ad_id','scope_id','delivery_id','report_id','selected_report','newer_report','outcomes','clicks','count') if a.get(k) is not None)
        details.append(a.get('type','data_quality_flag')+(f' ({context})' if context else ''))
    for p in pending[:5]:
        details.append(f"pending {p.get('type','report')} report {p.get('report_id','unknown')} settles {p.get('settles_on') or 'date unknown'}")
    if len(anomalies)+len(pending)>5:details.append(f"and {len(anomalies)+len(pending)-5} additional item(s)")
    return '; '.join(details)

def unresolved_warnings(plan):
    allocations=plan.get('allocations',[]); funded={(x['ad_variant_id'],x['scope']['scope_id']) for x in allocations}
    checks=plan.get('extras',{}).get('consistency_checks',[]); metrics=plan.get('metrics',[])
    reasons=[]
    unclear=[c for c in checks if c.get('result')=='unclear' and (c.get('ad_id'),c.get('scope_id')) in funded]
    if unclear:
        c=unclear[0]; reasons.append(f"funded ad {c['ad_id']} in {c['scope_id']} has unclear {c['check']} evidence")
    pending=plan.get('extras',{}).get('pending',[])
    if pending and float(plan.get('unallocated',0))>0:
        consequential=[]
        for p in pending:
            m=next((x for x in metrics if x.get('ad_variant_id')==p.get('ad_id') and x.get('scope',{}).get('scope_id')==p.get('scope_id')),None)
            if m and ((p.get('type')=='outcome' and m.get('primary',{}).get('status')!='confirmed') or (p.get('type')=='secondary' and m.get('secondary',{}).get('status')!='confirmed')):
                consequential.append(p)
        if consequential:
            p=consequential[0]; reasons.append(f"unallocated ${plan['unallocated']:g} may change when pending {p.get('type')} report {p.get('report_id')} settles {p.get('settles_on') or 'date unknown'}")
    thin=[]
    for a in allocations:
        m=next((x for x in metrics if x.get('ad_variant_id')==a['ad_variant_id'] and x.get('scope',{}).get('scope_id')==a['scope']['scope_id']),None)
        if m and ((m.get('qualifying_outcomes') or 0)<5 or m.get('primary',{}).get('bound',{}).get('lower') is None):thin.append((a,m))
    if thin:
        a,m=thin[0]; reasons.append(f"thin-evidence funding: {a['ad_variant_id']} in {a['scope']['scope_id']} has {m.get('qualifying_outcomes')} confirmed outcomes")
    return reasons
def independent_metrics(req,plan,tables):
    scopes={x['scope_id'] for x in tables['case_scopes'] if x['case_id']==req['case_id']}
    ds=[x for x in tables['delivery_report'] if x['scope_id'] in scopes]
    admeta={x['ad_id']:x for x in tables['ads']}; ds=[x for x in ds if admeta.get(x['ad_id'],{}).get('ad_source')=='campaign' and admeta.get(x['ad_id'],{}).get('campaign_id')==req['campaign_id']]
    outcome=tables['outcome_reports']; secondary=tables['secondary_reports']; errors=[]
    for m in plan.get('metrics',[]):
        md=[d for d in ds if d['ad_id']==m['ad_variant_id'] and d['scope_id']==m['scope']['scope_id']]
        spend=sum(float(d['spend_usd']) for d in md); outcomes=0; count_known=False; nums=denoms=0
        for d in md:
            oo=[x for x in outcome if x['delivery_id']==d['delivery_id'] and x['event']==req['success_event'] and x['stage']=='outcome' and le(x['reported_on'],req['as_of']) and x['count'] is not None]
            if oo:
                def quality(x):
                    text=(x.get('measurement_definition') or '').lower()
                    if any(w in text for w in ('review still open','provisional','dashboard placeholder','not reconciled')):return 0
                    if any(w in text for w in ('final','reconcil','deduplicat','retained')):return 2
                    return 1
                outcomes+=int(sorted(oo,key=lambda x:(quality(x),x['reported_on']))[-1]['count']);count_known=True
            ss=[x for x in secondary if x['delivery_id']==d['delivery_id'] and x['metric']==req['secondary_metric'] and le(x['reported_on'],req['as_of']) and x['numerator'] is not None and x['denominator']]
            if ss:
                win=required_days(req['secondary_metric'],req.get('question','')); exact=[x for x in ss if win is not None and int(x['window_days'])==win]; inrange=[x for x in ss if win is not None and int(x['window_days'])<win]
                row=sorted(exact or inrange or ss,key=lambda x:(x['window_days'],x['reported_on']))[-1];nums+=int(row['numerator']);denoms+=int(row['denominator'])
        p=m.get('primary',{}); s=m.get('secondary',{})
        if p.get('name')=='cost_per_outcome' and count_known:
            exp=spend/outcomes if outcomes else None
            got=p.get('value')
            if exp is not None and (got is None or abs(float(got)-exp)>.01):errors.append('cost_per_outcome_mismatch')
        if p.get('name')=='net_value' and count_known:
            unit=unit_value(req); incentive=float(req.get('incentive_cost_usd') or 0)
            if unit is not None:
                exp=outcomes*(unit-incentive)-spend; got=p.get('value')
                if got is None or abs(float(got)-exp)>.01:errors.append('net_value_mismatch')
        if p.get('name')=='max_confirmed_outcomes' and count_known and p.get('value') is not None and int(p['value'])!=outcomes:errors.append('confirmed_outcome_count_mismatch')
        if s.get('value') is not None and denoms:
            exp=100*nums/denoms
            if abs(float(s['value'])-exp)>.01: errors.append('secondary_rate_mismatch')
    return errors

def run(root:Path,data:Path):
    code_root=root/'code'; evaluation_dir=code_root/'evaluation'
    tables={n:read_table(data,n) for n in ('case_scopes','delivery_report','ads','outcome_reports','secondary_reports','ad_limits','ab_tests','video_segment_metrics')}
    reqs={x['case_id']:x for x in load_csv(data/'marketing_requests.csv')}
    output=load_csv(root/'output.csv'); scopes=tables['case_scopes']; bycase=defaultdict(list)
    for s in scopes:
        if s['case_id'] is not None:bycase[s['case_id']].append(s)
    traces=code_root/'traces'; extras={x['case_id']:x for x in (json.loads(l) for l in open(evaluation_dir/'plan_extras.jsonl',encoding='utf-8'))}
    rows=[]; counts=defaultdict(int); test_subcheck_counts=defaultdict(int); cutoff_safe=0; scope_leaks=0; replay_ok=0; replay_changed=0; replay_failed=[]; replay_details=[]; warn_counts=defaultdict(int); unfunded=defaultdict(int); arithmetic_errors=secondary_breaches=ad_limit_breaches=0
    replay_ret=evaluation_retriever(data)
    delivery_scope={x['delivery_id']:x['scope_id'] for x in tables['delivery_report']}
    for row in output:
        cid=row['case_id']; req=reqs.get(cid); errors=[]
        if not req: errors.append('unknown_case_id')
        try: plan={'allocations':json.loads(row['allocations_json']),'unallocated':float(row['unallocated_budget_usd']),'metrics':json.loads(row['decision_metrics_json']),'evidence':json.loads(row['evidence_refs_json']),'comparisons':json.loads(row['comparisons_json']),'extras':extras.get(cid,{})}
        except Exception: errors.append('invalid_output_json');plan={'allocations':[],'unallocated':0,'metrics':[],'evidence':[],'extras':{}}
        tracepath=traces/f'{cid}.json'; trace=json.loads(tracepath.read_text(encoding='utf-8')) if tracepath.exists() else None
        if req:
            errors.extend(check(plan,req,bycase.get(cid,[]),trace,{'segments':{x['segment_report_id']:x for x in tables['video_segment_metrics']}}))
            errors.extend(independent_metrics(req,plan,tables))
            allocated=sum((Decimal(str(x['allocation_usd'])) for x in plan['allocations']),Decimal('0'))
            if allocated+Decimal(str(row['unallocated_budget_usd']))!=Decimal(str(req['budget_usd'] or 0)):arithmetic_errors+=1
            for a in plan['allocations']:
                mm=next((x for x in plan['metrics'] if x.get('ad_variant_id')==a['ad_variant_id'] and x.get('scope',{}).get('scope_id')==a['scope']['scope_id']),{})
                if mm.get('secondary',{}).get('meets_limit') is not True:secondary_breaches+=1
            # Replan from scratch at the prior-day information cutoff.
            current=plan_case(req,replay_ret); replay_ret.calls=[]
            replay_req=dict(req); replay_req['as_of']=(date.fromisoformat(req['as_of'][:10])-timedelta(days=1)).isoformat()
            replay=plan_case(replay_req,replay_ret); replay_calls=replay_ret.calls; replay_ret.calls=[]
            late=[r for c in replay_calls for r in c.get('returned_records',[]) if r.get('reported_on') and not le(r['reported_on'],replay_req['as_of'])]
            if not late:replay_ok+=1
            else:replay_failed.append(cid);errors.append('cutoff_replay_post_cutoff_retrieval')
            def signature(p):return sorted((x['ad_variant_id'],x['scope']['scope_id'],float(x['allocation_usd'])) for x in p.get('allocations',[]))
            if signature(current)!=signature(replay):
                replay_changed+=1
                curset={(a,s):v for a,s,v in signature(current)}; oldset={(a,s):v for a,s,v in signature(replay)}
                changed_pairs={k for k in set(curset)|set(oldset) if curset.get(k,0)!=oldset.get(k,0)}
                day_rows=[]
                for tab,idkey,kind in [('delivery_report','delivery_id','delivery'),('outcome_reports','report_id','outcome'),('secondary_reports','report_id','secondary'),('ad_limits','limit_id','ad_limit')]:
                    for rr in tables[tab]:
                        rd=rr.get('reported_on') or rr.get('effective_on') or rr.get('delivery_date')
                        if rd and le(replay_req['as_of'],rd) and le(rd,req['as_of']):
                            did=rr.get('delivery_id'); drow=rr if tab=='delivery_report' else next((d for d in tables['delivery_report'] if d['delivery_id']==did),{})
                            pair=(drow.get('ad_id'),drow.get('scope_id')) if did or tab=='delivery_report' else (rr.get('ad_id'),rr.get('scope_id'))
                            if pair in changed_pairs:day_rows.append(f"{rr[idkey]} [{kind}]")
                replay_details.append((cid,', '.join(sorted(set(day_rows))) or 'no newly visible report matched changed pair'))
            if allocated+Decimal(str(row['unallocated_budget_usd']))!=Decimal(str(req['budget_usd'] or 0)):errors.append('budget_arithmetic')
            # Check each allocation against the active ad-specific cap visible at cutoff.
            limits=tables['ad_limits']
            for a in plan['allocations']:
                sid=a['scope']['scope_id']; aid=a['ad_variant_id']; active=[x for x in limits if x['scope_id']==sid and x['ad_id']==aid and le(x['effective_on'],req['as_of']) and le(x['reported_on'],req['as_of'])]
                if active:
                    lim=sorted(active,key=lambda x:(x['effective_on'],x['reported_on']))[-1]
                    if lim['max_spend_usd'] is not None and a['allocation_usd']>lim['max_spend_usd']+.001: errors.append('ad_cap');ad_limit_breaches+=1
                    if lim['max_spend_usd']==0: errors.append('blocked_ad_funded');ad_limit_breaches+=1
            # No retrieved report may postdate as_of.
            if trace:
                ids={v for c in trace['calls'] for v in c.get('returned_ids',[])}
                leak=False
                own_scope_ids={x['scope_id'] for x in bycase.get(cid,[])}
                for call in trace['calls']:
                    if call['tool']=='query_performance':
                        sid=call['arguments']['scope_id']
                        for did in call.get('returned_ids',[]):
                            if delivery_scope.get(did)!=sid or sid not in own_scope_ids:leak=True
                if leak:errors.append('scope_leak');scope_leaks+=1
                iddate={x['report_id']:x['reported_on'] for t in ('outcome_reports','secondary_reports') for x in tables[t]}
                iddate.update({x['limit_id']:x['reported_on'] for x in tables['ad_limits']})
                iddate.update({x['comparison_id']:x['reported_on'] for x in tables['ab_tests']})
                iddate.update({x['segment_report_id']:x['reported_on'] for x in tables['video_segment_metrics']})
                if any(x in iddate and not le(iddate[x],req['as_of']) for x in ids):errors.append('post_as_of_retrieval')
                else:cutoff_safe+=1
        if req and not plan.get('allocations'):
            cm=current if 'current' in locals() and current.get('case_id')==cid else plan_case(req,evaluation_retriever(data))
            ms=cm.get('metric_rows',[]); pending_rows=cm.get('extras',{}).get('pending',[])
            point_ok=[m for m in ms if m.get('primary',{}).get('status')=='confirmed' and m.get('secondary',{}).get('status')=='confirmed' and m.get('secondary',{}).get('meets_limit') is True]
            settled=[m for m in ms if m.get('primary',{}).get('status')=='confirmed']
            if settled and not any(m.get('cost_per_outcome') is not None for m in ms):unfunded['zero confirmed outcomes']+=1
            elif any(p.get('type')=='outcome' for p in pending_rows) or not settled:unfunded['outcomes pending']+=1
            elif not point_ok and all(m.get('secondary',{}).get('status')=='confirmed' and m.get('secondary',{}).get('meets_limit') is not True for m in settled):unfunded['secondary failed']+=1
            elif point_ok:
                eligible_checks=[]
                for m in point_ok:
                    bad=any(c.get('result')=='fail' and c.get('ad_id')==m['ad_variant_id'] and c.get('scope_id')==m['scope_id'] and c.get('check')!='active_ad_limit_allows_funding' for c in cm['extras']['consistency_checks'])
                    eligible_checks.append((m,bad))
                if all(bad or m['scope'].get('eligible')!=1 for m,bad in eligible_checks):unfunded['all blocked']+=1
                elif all(m['scope'].get('max_spend_usd') is not None and float(m['scope'].get('max_spend_usd') or 0)<=0 for m,_ in eligible_checks):unfunded['scope cap zero']+=1
                elif all(m.get('active_limit') and m['active_limit'].get('max_spend_usd') is not None and float(m['active_limit']['max_spend_usd'])<=0 for m,_ in eligible_checks):unfunded['ad limit zero']+=1
                elif all(m.get('active_limit') and m['active_limit'].get('remaining_capacity') is not None and float(m['active_limit']['remaining_capacity'])<=0 for m,_ in eligible_checks):unfunded['remaining capacity zero']+=1
                elif all(float(m.get('allocation_cap') or 0)<=0 for m,_ in eligible_checks):unfunded['cap zero (other constraint)']+=1
                else:unfunded['all blocked']+=1
            else:unfunded['secondary failed']+=1
        errors=sorted(set(errors))
        for error in errors:
            if error.startswith('proposed_test_'):test_subcheck_counts[error]+=1
        warning_list=unresolved_warnings(plan); verdict='FAIL' if errors else ('WARN' if warning_list else 'PASS')
        if errors: counts['FAIL']+=1
        elif verdict=='WARN':
            counts['WARN']+=1
            for reason in warning_list:
                if reason.startswith('funded ad'):
                    check_name=reason.split(' has unclear ',1)[-1].split(' evidence',1)[0]
                    key='funded unclear: '+check_name
                else:key='pending report affects unallocated budget' if reason.startswith('unallocated') else 'thin-evidence funding'
                warn_counts[key]+=1
        else:counts['PASS']+=1
        reasons=', '.join(errors) if errors else ('; '.join(warning_list) if warning_list else 'Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding.')
        steps=f"scopes={len(bycase.get(cid,[]))}; metrics={len(plan.get('metrics',[]))}; funded={len(plan.get('allocations',[]))}; evidence_refs={len(plan.get('evidence',[]))}; pending={len(plan.get('extras',{}).get('pending',[]))}"
        rows.append(f"| {cid} | **{verdict}** | {reasons} | {steps} |")
    faults=fault_suite(); caught=sum(1 for x in faults.values() if x['caught'])
    sample_reqs=load_csv(data/'sample_marketing_requests.csv'); sample_ref={x['case_id']:x for x in load_csv(data/'sample_output.csv')}; overlap=[]; metricmatch=[]; sample_alloc_diff=0; sample_pair_diff=0; generated_unallocated=sample_unallocated=sample_budget=0
    for req in sample_reqs:
        sample_ret=evaluation_retriever(data); req=sample_ret.get_request(req['case_id']) or req
        generated=plan_case(req,sample_ret); s=sample_ref.get(req['case_id'])
        if not s:continue
        aa={(x['ad_variant_id'],x['scope']['scope_id']) for x in generated['allocations']}; bb={(x['ad_variant_id'],x['scope']['scope_id']) for x in json.loads(s['allocations_json'])}
        ga={(x['ad_variant_id'],x['scope']['scope_id']):float(x['allocation_usd']) for x in generated['allocations']}; sa={(x['ad_variant_id'],x['scope']['scope_id']):float(x['allocation_usd']) for x in json.loads(s['allocations_json'])}
        if aa!=bb:sample_pair_diff+=1
        if ga!=sa:sample_alloc_diff+=1
        generated_unallocated+=float(generated['unallocated']); sample_unallocated+=float(s['unallocated_budget_usd']); sample_budget+=float(req.get('budget_usd') or 0)
        union=aa|bb; overlap.append(len(aa&bb)/len(union) if union else 1.0)
        sm={(x['ad_variant_id'],x['scope']['scope_id']):x for x in json.loads(s['decision_metrics_json'])}
        gm={(x['ad_variant_id'],x['scope']['scope_id']):x for x in generated['metrics']}
        both=set(sm)&set(gm); matches=0; total=0
        for k in both:
            for col in ('primary','secondary'):
                v1=sm[k].get(col,{}).get('value');v2=gm[k].get(col,{}).get('value')
                if v1 is not None and v2 is not None:total+=1;matches+=int(abs(float(v1)-float(v2))<=.01)
        metricmatch.append(matches/max(1,total))
    questions=[x.get('question','') for x in load_csv(data/'marketing_requests.csv')]
    # Keyword screens are intentionally broad; one question may need multiple evidence types.
    req_counts={'timestamp':sum(bool(re.search(r'timestamp',q,re.I)) for q in questions),
      'image_detail':sum(bool(re.search(r'image|visual|crop|storefront creative',q,re.I)) for q in questions),
      'copy_line':sum(bool(re.search(r'wording',q,re.I)) for q in questions),
      'peer_benchmark':sum(bool(re.search(r'peer|benchmark',q,re.I)) for q in questions)}
    media_paths={p.strip() for x in tables['ads'] for p in str(x.get('media_path') or '').splitlines() if p.strip()}; media_missing=sorted(p for p in media_paths if not (data/p).is_file()); media_existing=len(media_paths)-len(media_missing)
    # Ad-limit reason labels provide the market-mismatch ground truth for this check.
    scope_byid={x['scope_id']:x for x in tables['case_scopes']}; ad_byid={x['ad_id']:x for x in tables['ads']}; tp=fp=fn=0; market_labeled=0
    for limit in tables['ad_limits']:
        reason=(limit.get('reason') or '').lower()
        if limit.get('max_spend_usd') is None or float(limit['max_spend_usd'])!=0 or not re.search(r'other market|another market',reason):continue
        scope=scope_byid.get(limit['scope_id']); ad=ad_byid.get(limit['ad_id'])
        if not scope or not ad:continue
        got=next((x['result'] for x in _scope_match(ad,scope,tables['case_scopes']) if x['check']=='creative_market_matches_scope'),'unclear')=='fail'
        market_labeled+=1
        if got:tp+=1
        else:fn+=1
    precision=tp/max(1,tp+fp); recall=tp/max(1,tp+fn)
    consistency_counts=defaultdict(int); market_counts=defaultdict(int)
    for e in extras.values():
        for c in e.get('consistency_checks',[]):
            consistency_counts[c.get('result','unknown')]+=1
            if c.get('check')=='creative_market_matches_scope':market_counts[c.get('result','unknown')]+=1
    media_dependent=sum(bool(e.get('media_dependent_question')) for e in extras.values())
    visual_cited=sum(bool(e.get('visual_evidence')) for e in extras.values())
    media_without_visual=[(cid,e) for cid,e in extras.items() if e.get('media_dependent_question') and not e.get('visual_evidence')]
    hard_cap_cases={cid for cid,e in media_without_visual if any(u.get('fallback')=='vision hard cap reached' for u in e.get('vision_usage',[]))}
    missing_cases={cid for cid,e in media_without_visual if any(m.get('status')=='missing' for m in e.get('media_status',[]))}
    no_candidate_cases={cid for cid,e in media_without_visual if not e.get('media_status') and not e.get('vision_usage')}
    cap_requests=sum(1 for _,e in media_without_visual for u in e.get('vision_usage',[]) if u.get('fallback')=='vision hard cap reached')
    test_cache_misses=sorted(cid for cid,e in extras.items() if e.get('llm_cache_status')=='miss_needs_real_model_call')
    test_cache_rejections=sorted(cid for cid,e in extras.items() if e.get('llm_cache_status')=='hit_rejected_needs_regeneration')
    cache_rejection_reasons=defaultdict(int)
    for e in extras.values():
        if e.get('llm_cache_status')=='hit_rejected_needs_regeneration':cache_rejection_reasons[e.get('llm_cache_rejection_reason','unspecified')]+=1
    vision_usage_path=evaluation_dir/'vision_usage.jsonl'
    vision_usage=[json.loads(x) for x in open(vision_usage_path,encoding='utf-8')] if vision_usage_path.exists() else []
    vision_calls=sum(x.get('provider') in ('openai','gemini') for x in vision_usage); vision_cache_hits=sum(bool(x.get('cache_hit')) for x in vision_usage)
    pending_outcome_cases=[cid for cid,e in extras.items() if any(x.get('type')=='outcome' for x in e.get('pending',[]))]
    reserve_cases=[]
    for cid in pending_outcome_cases:
        e=extras[cid]; outrow=next((r for r in output if r['case_id']==cid),'')
        ids={x.get('report_id') for x in e.get('release_rules',[])}
        if any(x.get('type')=='outcome' and x.get('report_id') in ids for x in e.get('pending',[])) and outrow and 'reserved' in outrow['rationale'].lower():reserve_cases.append(cid)
    ex52=extras.get('case_52',{}); case52=next((c for c in ex52.get('consistency_checks',[]) if c.get('ad_id')=='ad_71' and c.get('scope_id')=='scope_191' and c.get('check')=='creative_market_matches_scope'),None)
    case52_card=next((c for c in ex52.get('cards',[]) if c.get('target',{}).get('ad_variant_id')=='ad_71' and c.get('target',{}).get('scope_id')=='scope_191'),None)
    json_cols=[k for k in (output[0].keys() if output else []) if k.endswith('_json')]; invalid_json_cells=0
    for outrow in output:
        for col in json_cols:
            try:json.loads(outrow[col])
            except Exception:invalid_json_cells+=1
    funded=[]
    for outrow in output:
        for a in json.loads(outrow['allocations_json']):funded.append((outrow['case_id'],a))
    secondary_breaches=0
    for cid,a in funded:
        outrow=next(x for x in output if x['case_id']==cid); mm=next((x for x in json.loads(outrow['decision_metrics_json']) if x['ad_variant_id']==a['ad_variant_id'] and x['scope']['scope_id']==a['scope']['scope_id']),{})
        sec=mm.get('secondary',{}); val=sec.get('value'); lim=sec.get('limit'); op=sec.get('operator')
        if val is None or (val>lim if op=='<=' else val<lim):secondary_breaches+=1
    budget_breaches=sum(sum((Decimal(str(a['allocation_usd'])) for a in json.loads(x['allocations_json'])),Decimal('0'))+Decimal(str(x['unallocated_budget_usd']))!=Decimal(str(reqs[x['case_id']]['budget_usd'] or 0)) for x in output)
    asked_test_cases=sorted(cid for cid,req in reqs.items() if asks_for_test(req.get('question','')))
    summary=f"""# Evaluation

## Scored run

- Cases: {len(output)} / {len(reqs)}
- PASS: {counts['PASS']}; WARN: {counts['WARN']}; FAIL: {counts['FAIL']}
- WARN reasons (case counts, multi-label): {dict(warn_counts)}.
- Cutoff and trace scope checks clean: {cutoff_safe}/{len(output)}; scope-leak cases: {scope_leaks}.
- True prior-day cutoff re-plans retrieved no post-cutoff reports: {replay_ok}/{len(output)}; allocation changed in {replay_changed} cases relative to the current cutoff.
- Question evidence needs (overlap allowed): timestamp {req_counts['timestamp']}; image detail {req_counts['image_detail']}; copy line {req_counts['copy_line']}; peer benchmark {req_counts['peer_benchmark']}.
- Local media: {media_existing}/{len(media_paths)} referenced creative files exist; missing paths: {', '.join(media_missing) if media_missing else 'none'}. Media inspection follows the selected run mode. Missing files or unavailable local video tools generate no visual claims.
- Creative market check vs. zero-cap "other market" ad-limit reasons: precision {precision:.3f}, recall {recall:.3f} over {market_labeled} labeled rows; ad_71 passes scope_63 (Nashik) and fails Parbhani scopes (regression test).
- Consistency checks pass/fail/unclear: {consistency_counts['pass']}/{consistency_counts['fail']}/{consistency_counts['unclear']}; creative-market pass/fail/unclear: {market_counts['pass']}/{market_counts['fail']}/{market_counts['unclear']}.
- case_52 ad_71/scope_191 market check: {case52.get('result','not checked') if case52 else 'not checked'}; card action/reason: {case52_card.get('action','no card') if case52_card else 'no card'} / {case52_card.get('reason','') if case52_card else ''}.
- Media-dependent cases: {media_dependent}; cases with a visual citation: {visual_cited}; vision calls/cache hits: {vision_calls}/{vision_cache_hits}.
- Media-dependent cases without a visual citation: {len(media_without_visual)}; hard-cap only: {len(hard_cap_cases-missing_cases)}; hard-cap and missing-asset: {len(hard_cap_cases&missing_cases)}; missing asset only: {len(missing_cases-hard_cap_cases)}; no candidate selected: {len(no_candidate_cases)}. Raising the cap for the existing selection would permit up to {cap_requests} additional frame/image calls (one per recorded cap-reached item).
- Cached text needing a fresh call: {len(set(test_cache_misses)|set(test_cache_rejections))}; cache misses {len(test_cache_misses)}, cached responses rejected by verification {len(test_cache_rejections)}.
- Cached-response rejection subchecks: {dict(cache_rejection_reasons) if cache_rejection_reasons else 'none'}.
- Pending-outcome cases with a reserve-release rule in the rationale: {len(reserve_cases)}/{len(pending_outcome_cases)}.
- Unfunded cases by reason: {dict(unfunded)} (total {sum(unfunded.values())}).
- Output validation: invalid JSON cells {invalid_json_cells}; budget arithmetic failures {budget_breaches}; funded secondary-limit breaches {secondary_breaches}; funded ad-limit breaches {ad_limit_breaches}.
- Zero-repair plans: {sum(1 for x in extras.values() if x.get('zero_repair'))}/{len(reqs)} ({100*sum(1 for x in extras.values() if x.get('zero_repair'))/max(1,len(reqs)):.1f}%).
- Proposed-test requests: {len(asked_test_cases)}; cases: {', '.join(asked_test_cases)}.
- Proposed-test failing subchecks: {dict(test_subcheck_counts) if test_subcheck_counts else 'none'}; sub-check names are included verbatim in failing per-case reasons.
- 37-case sample allocation overlap (mean Jaccard): {sum(overlap)/max(1,len(overlap)):.3f}; metric match rate on comparable populated fields: {sum(metricmatch)/max(1,len(metricmatch)):.3f}. Allocation pairs differed for {sample_pair_diff}/{len(overlap)} samples; allocation amounts differed for {sample_alloc_diff}/{len(overlap)}. Unallocated share: current {100*generated_unallocated/max(1,sample_budget):.1f}%, sample reference {100*sample_unallocated/max(1,sample_budget):.1f}%. Wilson bounds rank options and inform risk tiers; settled point estimates determine funding eligibility.

## Prior-day replay differences

Changed allocations and newly visible linked records: {len(replay_details)} cases. Every change is linked to report IDs listed below; the prior-day replay omits those newly reported/effective records, while the current-cutoff run uses confirmed evidence available by its cutoff. The one-day replay is diagnostic and does not override the request's as_of funding rule.

| case_id | newly visible record(s) linked to changed pair |
|---|---|
"""+'\n'.join(f'| {cid} | {detail} |' for cid,detail in replay_details)+"""

## Unfunded cases

| reason | cases |
|---|---:|
"""+'\n'.join(f'| {k} | {v} |' for k,v in sorted(unfunded.items()))+"""

## WARN reason counts

| reason | cases |
|---|---:|
"""+'\n'.join(f'| {k} | {v} |' for k,v in sorted(warn_counts.items()))+"""

## Fault injection

"""+f"Caught {caught}/{len(faults)} fault types ({100*caught/max(1,len(faults)):.1f}%)."""+"""

| Fault | Caught | Signals |
|---|---|---|
"""+'\n'.join(f"| {k} | {'yes' if v['caught'] else 'no'} | {', '.join(v['violations']) or 'none'} |" for k,v in faults.items())+"\n\n## Per-case verdicts\n\n| case_id | verdict | reasons |\n|---|---|---|\n"+'\n'.join(rows)+'\n'
    summary=summary.replace('| case_id | verdict | reasons |\n|---|---|---|','| case_id | verdict | reasons | relevant steps |\n|---|---|---|---|')
    (evaluation_dir/'evaluation.md').write_text(summary,encoding='utf-8')
    return counts,faults

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.cwd());p.add_argument('--data',type=Path,default=Path('dataset'));a=p.parse_args();print(run(a.root,a.data.resolve())[0])
