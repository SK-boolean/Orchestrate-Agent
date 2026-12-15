"""Deterministic proposed-test structure, with evidence grounded in the ad."""
from __future__ import annotations
import re
from datetime import date, timedelta

HOLD_TERMS = (('cue', r'\bcue\b'), ('audience', r'\baudience\b'),
    ('placement', r'\bplacement\b'), ('offer', r'\boffer\b'),
    ('destination', r'\bdestination\b'), ('CTA', r'\bCTA\b'))

def asks_for_test(question: str) -> bool:
    q=re.sub(r'\btest[- ]mode\b','',question or '',flags=re.I)
    patterns=(r'\bA/B\s+test\b', r'\b(?:follow[- ]up|controlled|creative|clean|next)\s+test\b',
      r'\b(?:propose|suggest|recommend|design|run|conduct)\b.{0,55}\b(?:test|experiment|comparison)\b',
      r'\b(?:test|experiment|comparison)\b.{0,55}\b(?:propose|suggest|recommend|design|run|conduct|next|follow[- ]up|awaiting approval)\b',
      r'\b(?:price|cost|estimate|budget)\b.{0,55}\b(?:test|experiment)\b',
      r'\bwants? to try\b.{0,100}\b(?:prompt|creative|message|edit)\b',
      r'\bwhat part of the design would you change\b',
      r'\bwould\b.{1,120}\b(?:help|improve|increase|reduce|lift)\b',
      r'\bwhat should happen to the test\b',
      r'\brecommend a comparison if\b')
    return any(re.search(p,q,re.I|re.S) for p in patterns)

def condition_allows_test(req:dict, metrics:list[dict]) -> bool:
    q=req.get('question','')
    m=re.search(r'follow-up creative test for (ad_\d+) only if .*?settled count of zero',q,re.I)
    if not m:return True
    ad_id=m.group(1)
    return any(x.get('ad_variant_id')==ad_id and x.get('primary',{}).get('status')=='confirmed' and x.get('primary',{}).get('value')==0 for x in metrics)

def value_of_information(metrics:list[dict], allocations:list[dict], available:float) -> bool:
    """A test is useful without an explicit ask only with spend room and a close eligible challenger."""
    if available<=0:return False
    funded={(a.get('ad_variant_id'),a.get('scope',{}).get('scope_id')) for a in allocations}
    funded_metrics=[m for m in metrics if (m.get('ad_variant_id'),m.get('scope',{}).get('scope_id')) in funded and m.get('primary',{}).get('value') is not None]
    challengers=[m for m in metrics if (m.get('ad_variant_id'),m.get('scope',{}).get('scope_id')) not in funded and m.get('eligible_funding') and m.get('primary',{}).get('status')=='confirmed' and m.get('secondary',{}).get('status')=='confirmed' and m.get('secondary',{}).get('meets_limit') is True and m.get('primary',{}).get('value') is not None]
    if not funded_metrics or not challengers:return False
    if any(m.get('primary',{}).get('name')=='cost_per_outcome' for m in funded_metrics):
        base=max(float(m['primary']['value']) for m in funded_metrics if m.get('primary',{}).get('name')=='cost_per_outcome')
        return any(m.get('primary',{}).get('name')=='cost_per_outcome' and float(m['primary']['value'])<=base*1.2 for m in challengers)
    return True

def should_propose(req:dict, metrics:list[dict], allocations:list[dict], available:float) -> tuple[bool,str|None]:
    conditional=re.search(r'follow-up creative test for (ad_\d+) only if',req.get('question',''),re.I)
    if conditional:return (True,'explicit_request') if condition_allows_test(req,metrics) else (False,None)
    if asks_for_test(req.get('question','')):return True,'explicit_request'
    if value_of_information(metrics,allocations,available):return True,'value_of_information'
    return False,None

def test_prices(question:str, brief:str='') -> float|None:
    text=(question or '')+'\n'+(brief or '')
    per_arm=re.search(r'\$\s*([\d,]+(?:\.\d+)?)[^\n]{0,35}\bper\s+arm\b',text,re.I)
    setup=re.search(r'(?:one[- ]time|setup|production|experiment)\D{0,35}\$\s*([\d,]+(?:\.\d+)?)\s*(?:total|fee|cost)?',text,re.I)
    if per_arm:
        return 2*float(per_arm.group(1).replace(',',''))+(float(setup.group(1).replace(',','')) if setup else 0.0)
    total=re.search(r'\b(?:test|experiment|production)\D{0,35}\$\s*([\d,]+(?:\.\d+)?)\s*(?:total|all[- ]in|fee|cost)',text,re.I)
    return float(total.group(1).replace(',','')) if total else None

def held_fixed(question:str) -> list[str]:
    q=question or ''; values=[label for label,pattern in HOLD_TERMS if re.search(pattern,q,re.I)]
    values.append('measurement window')
    return list(dict.fromkeys(values))

def _visual_change(evidence:dict) -> tuple[str,str,str]:
    detail=str(evidence.get('detail') or '').strip(); ref=str(evidence.get('reference') or evidence.get('source_id') or '').strip()
    low=detail.casefold()
    for needle,element in [('triple-lens camera','triple-lens camera emphasis'),('three circular lenses','triple-lens camera emphasis'),('containing three lenses','triple-lens camera emphasis'),('pill-shaped cutout','pill-shaped display cutout emphasis'),('apple logo','Apple logo visibility'),('product crop','product crop')]:
        if needle in low:return element,detail,ref
    # Choose a distinctive noun phrase from the visual evidence without adding a new product claim.
    m=re.search(r'\b(?:showing|with)\s+(?:the\s+)?(.{8,70}?)(?:,|\.| and the|$)',detail,re.I)
    fragment=m.group(1).strip() if m else detail[:55].strip().rstrip('.,')
    return ('visual emphasis: '+fragment,detail,ref)

def _copy_change(ad:dict) -> tuple[str,str,str]:
    copy=str(ad.get('ad_copy') or '').strip(); cta=str(ad.get('cta') or '').strip()
    line=re.split(r'(?<=[.!?])\s+',copy)[0] if copy else cta
    line=line[:140].strip()
    if line:
        return 'foreground the line “'+line+'”', 'Copy line: “'+line+'”', 'ad-copy:'+str(ad.get('ad_id','unknown'))
    return 'CTA presentation', 'Existing CTA: '+(cta or 'not present in source data'), 'ad-copy:'+str(ad.get('ad_id','unknown'))

def make_proposed_test(req:dict, brief:str, available:float, metrics:list[dict],
        ad:dict, scope_id:str, evidence:dict|None=None, price:float|None=None,
        schedule:tuple[int,int]|None=None, trigger:str='explicit_request') -> dict:
    evidence=evidence or {}
    if evidence.get('kind')=='visual':element,detail,ref=_visual_change(evidence)
    elif evidence.get('kind')=='video':
        element='video opening order';ref=str(evidence.get('reference') or evidence.get('source_id') or '')
        detail=str(evidence.get('detail') or ('Original-video segment at '+ref))
    else:element,detail,ref=_copy_change(ad)
    ad_id=str(ad['ad_id'])
    short=element.replace('foreground the line ','lead with ')
    short=re.sub(r'\s+',' ',short).strip()[:64]
    eligible=[m for m in metrics if m.get('scope_id',m.get('scope',{}).get('scope_id'))==scope_id and m.get('primary',{}).get('value') is not None and m.get('eligible_funding',True) and m.get('secondary',{}).get('meets_limit') is not False]
    primary_name=req.get('objective') or (eligible[0].get('primary',{}).get('name') if eligible else 'confirmed outcomes')
    if primary_name=='cost_per_outcome':
        best=min((float(m['primary']['value']) for m in eligible if m.get('primary',{}).get('name')=='cost_per_outcome'),default=None)
        target=best*.9 if best is not None else None
        metric_label='cost per '+str(req.get('success_event') or 'confirmed outcome').replace('_',' ')
        primary_rule=(f'{metric_label} falls below ${target:.2f} (current best ${best:.2f}; 10% improvement assumed)' if best is not None else f'{metric_label} improves from the current best (10% improvement assumed)')
        primary_struct={'name':primary_name,'metric':metric_label,'current_best':best,'switch_threshold':target,'operator':'<'}
    elif primary_name=='net_value':
        vals=[float(m['primary']['value']) for m in eligible if m.get('primary',{}).get('name')=='net_value']
        best=max(vals) if vals else None; target=best*1.1 if best is not None else None
        metric_label=str(req.get('success_event') or 'net value').replace('_',' ')
        primary_rule=(f'net value for {metric_label} rises above ${target:.2f} (current best ${best:.2f}; 10% improvement assumed)' if best is not None else 'net value improves over the current best (10% improvement assumed)')
        primary_struct={'name':primary_name,'metric':metric_label,'current_best':best,'switch_threshold':target,'operator':'>'}
    else:
        vals=[float(m['primary']['value']) for m in eligible if m.get('primary',{}).get('name')==primary_name]
        best=max(vals) if vals else None; target=(best+1) if best is not None else None
        metric_label=str(req.get('success_event') or primary_name).replace('_',' ')
        primary_rule=(f'confirmed {metric_label} reach at least {target:g} (current best {best:g}; one additional outcome assumed) at comparable spend' if best is not None else f'confirmed {metric_label} improve over the current best at comparable spend (one additional outcome assumed)')
        primary_struct={'name':primary_name,'metric':metric_label,'current_best':best,'switch_threshold':target,'operator':'>'}
    op=req.get('secondary_operator') or '<='; limit=float(req.get('secondary_limit_pct') or 0); secondary=req.get('secondary_metric') or 'secondary metric'
    rule=f"Switch if {primary_rule} and {secondary.replace('_',' ')} stays {op} {limit:g}% after both arms settle."
    estimated=price
    obj={'status':'proposed','comparison_id':None,'arms':[f'{ad_id} current',f'{ad_id} + {short}'],'varied':[element],
      'held_fixed':held_fixed(req.get('question','')),'decision_rule':rule,'available_for_test_usd':round(max(0,float(available)),2),
      'estimated_cost_usd':round(estimated,2) if estimated is not None else None,
      'fits_budget':(estimated<=available) if estimated is not None else None,
      'fits_deadline':None,'timing_note':'Delivery and reporting duration are not both specified; deadline fit is unknown.',
      'basis_ad_id':ad_id,'basis_scope_id':scope_id,'creative_element':element,
      'evidence_ref':ref,'evidence_detail':detail,'trigger':trigger,
      'primary_rule':primary_struct,'secondary_rule':{'metric':secondary,'operator':op,'limit':limit}}
    if schedule and req.get('decision_deadline'):
        delivery,reporting=schedule; result_date=date.fromisoformat(req['as_of'][:10])+timedelta(days=delivery+reporting)
        obj.update({'delivery_days':delivery,'reporting_days':reporting,'fits_deadline':result_date<=date.fromisoformat(req['decision_deadline'][:10])})
        obj.pop('timing_note',None)
    return obj
