"""Deterministic metric aggregation and conservative bounds."""
from __future__ import annotations
import math, re
from collections import defaultdict
from .retrieval import le

def wilson(k,n,z=1.96):
    if n is None or n<=0 or k is None:return (None,None)
    if k<0 or k>n:return (None,None)
    p=k/n; den=1+z*z/n; center=(p+z*z/(2*n))/den
    half=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/den
    return max(0,center-half),min(1,center+half)

def pct_status(sec,required_window=None):
    if not sec:return 'unavailable'
    if sec.get('numerator') is None:return 'pending'
    if not sec.get('denominator'):return 'unavailable'
    if required_window is not None and sec.get('window_days',0)<required_window:return 'partial_window'
    return 'confirmed'

def required_days(metric,question=''):
    m=re.search(r'(\d+)[-_ ]day',metric or '',re.I)
    if m:return int(m.group(1))
    words={'one':1,'two':2,'three':3,'four':4,'five':5,'seven':7,'ten':10,'fourteen':14,'thirty':30,'ninety':90}
    m=re.search(r'\b('+'|'.join(words)+r')[_ -]day',metric or '',re.I)
    if m:return words[m.group(1).lower()]
    m=re.search(r'(\d+)\s*[- ]day',question,re.I)
    return int(m.group(1)) if m else None

def unit_value(req):
    if req.get('outcome_value_usd') not in ('',None):return float(req['outcome_value_usd'])
    # Case-specific prompt values such as "$22 per qualifying unit" already net of fees.
    hits=re.findall(r'\$(\d+(?:\.\d+)?)\s+per\s+(?:qualifying\s+)?(?:unit|order|reservation|download)',req.get('question',''),re.I)
    return float(hits[-1]) if hits else None

def aggregate(req,groups,trace_ids):
    event=req['success_event']; obj=req['objective']; metric=req.get('secondary_metric',''); operator=req.get('secondary_operator') or '<='; limit=float(req.get('secondary_limit_pct') or 0)
    unit=unit_value(req); result=[]; anomalies=[]
    for key,g in groups.items():
        scope=g['scope']; ad=g['ad']; ds=g['deliveries']; outcomes=0; outcome_known=False; pending=[]; spend=sum(float(d['spend_usd']) for d in ds); clicks=sum(int(d['clicks']) for d in ds); impr=sum(int(d['impressions']) for d in ds); inter=sum(int(d.get('interactions') or 0) for d in ds); starts=sum(int(d.get('video_starts') or 0) for d in ds)
        nums=denoms=0; windows=[]; orefs=[]; srefs=[]; frefs=[]; funnel=defaultdict(int); definitions=[]
        for d in ds:
            ors=g['outcomes'].get(d['delivery_id'],[]); chosen=[x for x in ors if x['event']==event and x['stage']=='outcome']
            event_groups=defaultdict(list)
            for x in ors:
                if x['stage']=='funnel':event_groups[x['event']].append(x)
            for fname,frs in event_groups.items():
                frs.sort(key=lambda x:x['reported_on']); fr=frs[-1]
                if fr['count'] is not None:funnel[fname]+=int(fr['count']);frefs.append(fr['report_id'])
            if chosen:
                def quality(x):
                    text=(x.get('measurement_definition') or '').lower()
                    if any(w in text for w in ('review still open','provisional','dashboard placeholder','not reconciled')):return 0
                    if any(w in text for w in ('final','reconcil','deduplicat','retained')):return 2
                    return 1
                latest=max(chosen,key=lambda x:x['reported_on']); chosen.sort(key=lambda x:(quality(x),x['reported_on'])); row=chosen[-1]
                if row['report_id']!=latest['report_id']:anomalies.append({'type':'reconciliation_definition_preferred','selected_report':row['report_id'],'newer_report':latest['report_id']})
                if row['count'] is None:
                    if row.get('settles_on') and not le(row.get('settles_on'),req['as_of']):pending.append({'report_id':row['report_id'],'settles_on':row.get('settles_on'),'type':'outcome'})
                    else:anomalies.append({'type':'null_outcome_not_pending_by_cutoff','report_id':row['report_id']})
                else:
                    outcomes+=int(row['count']); outcome_known=True; orefs.append(row['report_id'])
                definitions.append((row['reported_on'],row.get('measurement_definition') or '',row['report_id']))
                if len(chosen)>1: anomalies.append({'type':'revised_outcome','delivery_id':d['delivery_id'],'reports':[x['report_id'] for x in chosen]})
            ss=[x for x in g['secondary'].get(d['delivery_id'],[]) if x['metric']==metric]
            if ss:
                # Pick the required window when present; otherwise the widest available window not exceeding it.
                win=required_days(metric,req.get('question',''))
                exact=[x for x in ss if win is not None and int(x['window_days'])==win]
                inrange=[x for x in ss if win is not None and int(x['window_days'])<win]
                eligible_rows=exact or inrange or ss
                row=sorted(eligible_rows,key=lambda x:(x['window_days'],x['reported_on']))[-1]
                if row['numerator'] is None:
                    if row.get('settles_on') and not le(row.get('settles_on'),req['as_of']):pending.append({'report_id':row['report_id'],'settles_on':row.get('settles_on'),'type':'secondary'})
                    else:anomalies.append({'type':'null_secondary_not_pending_by_cutoff','report_id':row['report_id']})
                elif row.get('denominator',0)==0: anomalies.append({'type':'zero_denominator','report_id':row['report_id']})
                else: nums+=int(row['numerator']); denoms+=int(row['denominator']); srefs.append(row['report_id']); windows.append(int(row['window_days']))
                if len(ss)>1: anomalies.append({'type':'revised_secondary','delivery_id':d['delivery_id'],'reports':[x['report_id'] for x in ss]})
            if int(d['clicks'])>0 and d['delivery_id'] not in g['outcomes']:
                pass
        for _,definition,rid in definitions:
            if re.search(r'provisional|not reconciled|review still open',definition,re.I): anomalies.append({'type':'provisional_measurement_definition','report_id':rid,'definition':definition})
        if outcome_known and outcomes>clicks: anomalies.append({'type':'outcomes_exceed_clicks','ad_id':ad['ad_id'],'scope_id':scope['scope_id'],'outcomes':outcomes,'clicks':clicks})
        installs=sum(v for k,v in funnel.items() if 'install' in k.lower())
        if outcome_known and installs and outcomes>installs:anomalies.append({'type':'outcomes_exceed_installs','ad_id':ad['ad_id'],'scope_id':scope['scope_id'],'outcomes':outcomes,'installs':installs})
        rate=100*nums/denoms if denoms else None; ss_status='confirmed' if rate is not None else ('pending' if pending else 'unavailable')
        if rate is not None and any(x['type']=='secondary' for x in pending):ss_status='partial_window'
        if windows and required_days(metric,req.get('question','')) and min(windows)<required_days(metric,req.get('question','')): ss_status='partial_window'
        meets=None if rate is None or ss_status!='confirmed' else ((rate<=limit) if operator=='<=' else (rate>=limit))
        slo,shi=wilson(nums,denoms); sec_bound={'lower':round((slo or 0)*100,4) if slo is not None else None,'upper':round((shi or 0)*100,4) if shi is not None else None,'method':'95% Wilson interval'}
        p_lo,p_hi=wilson(outcomes,clicks)
        # Count-bound is projected from click conversions; suppress it as unusable below five confirmed outcomes.
        lower_outcomes=(p_lo*clicks) if p_lo is not None and outcomes>=5 else None
        cpo=spend/outcomes if outcomes>0 else None; cpo_upper=spend/lower_outcomes if lower_outcomes and lower_outcomes>0 else None
        outcome_pending=any(x['type']=='outcome' for x in pending)
        outcome_status=('partial_window' if outcome_pending else 'confirmed') if outcome_known else ('pending' if outcome_pending else 'unavailable')
        if obj=='cost_per_outcome': pv=cpo; primary_unit='USD'; primary_status=outcome_status; bound={'lower':round(cpo,4) if cpo is not None else None,'upper':round(cpo_upper,4) if cpo_upper is not None else None,'method':'95% Wilson lower bound on click-to-outcome rate; no bound below 5 outcomes'}
        elif obj=='net_value':
            incentive=float(req.get('incentive_cost_usd') or 0); contribution=(unit-incentive) if unit is not None else None
            pv=(outcomes*contribution-spend) if contribution is not None else None; primary_unit='USD'; primary_status=outcome_status if unit is not None else 'unavailable'; bound={'lower':round((lower_outcomes*contribution-spend),4) if lower_outcomes is not None and contribution is not None else None,'upper':round((p_hi*clicks*contribution-spend),4) if p_hi is not None and contribution is not None else None,'method':'Wilson outcome interval multiplied by net unit contribution after incentives'}
        else: pv=outcomes if outcome_known else None; primary_unit='count'; primary_status=outcome_status; bound={'lower':round(lower_outcomes,4) if lower_outcomes is not None else None,'upper':round(p_hi*clicks,4) if p_hi is not None else None,'method':'95% Wilson lower bound on click-to-outcome rate'}
        sr={'name':metric,'value':round(rate,4) if rate is not None else None,'unit':'percent','status':ss_status,'operator':operator,'limit':limit,'meets_limit':meets,'bound':sec_bound,'numerator':nums if denoms else None,'denominator':denoms if denoms else None,'window_days':min(windows) if windows else None}
        pr={'name':obj,'value':round(pv,4) if pv is not None else None,'unit':primary_unit,'status':primary_status,'bound':bound}
        max_bad=None
        if denoms and re.search(r'bad|late|reject|uninstall|return',metric,re.I):
            max_bad=math.floor(denoms*(limit/100 if operator=='<=' else (100-limit)/100))
        sr['max_tolerable_bad_events']=max_bad
        # Wilson bounds remain available for ranking/risk reporting, but settled point
        # estimates determine evidence eligibility for funding.
        allowed=bool(scope['eligible']==1 and primary_status=='confirmed' and meets is True)
        result.append({'ad_variant_id':ad['ad_id'],'scope_id':scope['scope_id'],'scope':scope,'ad':ad,'deliveries':ds,'spend_usd':spend,'clicks':clicks,'impressions':impr,'interactions':inter,'video_starts':starts,'funnel_counts':dict(funnel),'funnel_ref_ids':list(dict.fromkeys(frefs)),'outcomes':outcomes if outcome_known else None,'primary':pr,'secondary':sr,'pending':pending,'outcome_ref_ids':list(dict.fromkeys(orefs)),'secondary_ref_ids':list(dict.fromkeys(srefs)),'cost_per_outcome':cpo,'cost_per_outcome_upper':cpo_upper,'eligible_evidence':allowed,'anomaly_flags':anomalies})
    return result,anomalies
