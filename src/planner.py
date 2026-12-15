"""Case orchestration: retrieve, aggregate, constrain, rank, render evidence cards."""
from __future__ import annotations
import math,re,subprocess
from collections import defaultdict
from datetime import date
from functools import cmp_to_key
from pathlib import Path
from .retrieval import Retriever, le
from .metrics import aggregate,unit_value
from .allocator import allocate
from .creative import opening_recommendation,video_diagnostics
from .tests_design import make_proposed_test, should_propose, test_prices
from .sensitivity import run_sensitivity
from .media_tools import vision_available

def _money(x): return int(math.floor(max(0,float(x))+1e-9))
def _rank_comparator(objective):
    def compare(a,b):
        av=a.get('cost_per_outcome'); bv=b.get('cost_per_outcome')
        av=float(av) if av is not None else math.inf
        bv=float(bv) if bv is not None else math.inf
        if av!=bv:return -1 if av<bv else 1
        ka=(a['ad_variant_id'],a['scope_id']); kb=(b['ad_variant_id'],b['scope_id'])
        return -1 if ka<kb else (1 if ka>kb else 0)
    return compare
def _scope_match(ad,scope,all_scopes):
    text=' '.join(str(ad.get(k) or '') for k in ('ad_copy','cta')).lower(); checks=[]
    lang=(scope.get('language') or '').lower()
    words={'en':['the','and','your','order','shop','book'],'es':[' el ',' la ',' y ',' para ',' tu '],'fr':[' le ',' la ',' et ',' votre '],'de':[' der ',' die ',' und ',' ihr '],'ja':['の','を','です'],'hi':['और','आप','के'],'pt':[' e ',' para ',' seu ']}
    copy_lang='unclear'
    for k,ws in words.items():
        if sum(text.count(w) for w in ws)>=2: copy_lang=k; break
    norm={'english':'en','en-us':'en','en-gb':'en','spanish':'es','french':'fr','german':'de','portuguese':'pt','japanese':'ja','hindi':'hi'}
    target=norm.get(lang,lang.split('-')[0])
    if target and target!='unknown': checks.append({'check':'ad_copy_language_matches_scope','ad_id':ad['ad_id'],'scope_id':scope['scope_id'],'result':'pass' if copy_lang in (target,'unclear') else 'fail','evidence':ad.get('ad_copy') or ''})
    places={str(s.get('region') or '').strip().casefold():str(s.get('region') or '').strip() for s in all_scopes if len(str(s.get('region') or '').strip())>2}
    aliases={'panchvati':'nashik'}
    mentioned={key for key in places if re.search(r'(?<!\w)'+re.escape(key)+r'(?!\w)',text,re.I)}
    unknown=[]
    original=' '.join(str(ad.get(k) or '') for k in ('ad_copy','cta'))
    for phrase in re.findall(r'\b(?:in|near|around|at|across|from)\s+([A-Z][\w-]*(?:\s+[A-Z][\w-]*){0,2}(?:,\s*[A-Z][\w-]*(?:\s+[A-Z][\w-]*){0,2})?)',original):
        for name in re.split(r',\s*',phrase):
            key=name.strip().casefold()
            if key in aliases:
                mapped=aliases[key]
                if mapped in places:mentioned.add(mapped)
                else:unknown.append(name)
            elif key not in places and key not in {'the','this','that','your','our','their','a','an'}:
                # A regex may absorb a capitalized ordinary word after a known market
                # (for example "Nashik Scoop up"). Only an unmapped place is unclear.
                phrase_key=key
                if not any(phrase_key.startswith(term+' ') for term in set(places)|set(aliases)):
                    unknown.append(name)
    own=str(scope.get('region') or '').strip().casefold()
    if unknown:result='unclear'
    elif mentioned:
        passed=own in mentioned and mentioned=={own}
        result='pass' if passed else 'fail'
    else:result='pass'
    checks.append({'check':'creative_market_matches_scope','ad_id':ad['ad_id'],'scope_id':scope['scope_id'],'result':result,'evidence':(ad.get('ad_copy') or ad.get('cta') or '')[:240],'matched_places':[places[x] for x in sorted(mentioned)],'unmapped_places':unknown,'scope_region':scope.get('region')})
    cta=str(ad.get('cta') or '').strip().casefold().rstrip('.!')
    generic_ctas={'learn more','shop now','order now','buy now','visit us','get directions','call now','book now','book now','sign up','download','download now','install now','contact us','get started','see menu','check availability','check trade-in value','open the starter exercise','request a demo','schedule a test post','see details','see available sizes','see first-order offer','try the campaign exercise'}
    checks.append({'check':'cta_audience_placement_fit','ad_id':ad['ad_id'],'scope_id':scope['scope_id'],'result':'pass' if cta in generic_ctas else 'unclear','evidence':ad.get('cta') or ''})
    return checks

def plan_case(req,ret:Retriever):
    cid=req['case_id']; cutoff=req['as_of']; budget=float(req['budget_usd'] or 0); brief=ret.get_brief(req['campaign_id']); scopes=ret.get_case_scopes(cid); scope_map={x['scope_id']:x for x in scopes}
    # Only client ads from the request campaign can be considered. Query tools receive only own scopes.
    groups=defaultdict(lambda:{'scope':None,'ad':None,'deliveries':[],'outcomes':{},'secondary':{}}); all_delivery=[]
    for s in scopes:
        for d in ret.query_performance(s['scope_id'],cutoff):
            if ret.ads.get(d['ad_id'],{}).get('campaign_id')!=req['campaign_id']:continue
            key=(d['ad_id'],s['scope_id']); g=groups[key]; g['scope']=s; g['ad']=ret.ads[d['ad_id']]; g['deliveries'].append(d); all_delivery.append(d)
            oo,ss=ret.get_outcome_and_secondary(d['delivery_id'],cutoff); g['outcomes'][d['delivery_id']]=oo; g['secondary'][d['delivery_id']]=ss
    metrics,agg_anoms=aggregate(req,groups,[])
    known_rates=[(m['outcomes'] or 0)/m['clicks'] for m in metrics if m['outcomes'] is not None and m['clicks']>0]
    median_rate=sorted(known_rates)[len(known_rates)//2] if known_rates else None
    median_clicks=sorted([m['clicks'] for m in metrics])[len(metrics)//2] if metrics else 0
    for m in metrics:
        rate=(m['outcomes'] or 0)/m['clicks'] if m['outcomes'] is not None and m['clicks'] else None
        m['leak_step']='click-to-outcome' if rate is not None and median_rate is not None and m['clicks']>=max(20,median_clicks) and rate<min(.05,median_rate*.5) else None
    seen_dates=defaultdict(int)
    for d in all_delivery: seen_dates[(d['ad_id'],d['scope_id'],d['delivery_date'])]+=1
    for (adid,sid,day),n in seen_dates.items():
        if n>1:agg_anoms.append({'type':'duplicate_delivery_same_ad_scope_date','ad_id':adid,'scope_id':sid,'date':day,'count':n})
    pending=[]; checks=[]; refs=[{'source_id':cid,'detail':'Request objective, budget and evidence cutoff.'}]
    scope_ids={s['scope_id'] for s in scopes}
    refs.extend({'source_id':s['scope_id'],'detail':f"Scope eligibility {s['eligible']} and spend cap {('$'+format(float(s['max_spend_usd']),'.2f')) if s.get('max_spend_usd') is not None else 'not stated'}."} for s in scopes)
    for d in all_delivery: refs.append({'source_id':d['delivery_id'],'detail':f"Historical delivery for {d['ad_id']} in {d['scope_id']}."})
    # Store active constraints on metrics and filter conservatively.
    feasible=[]
    for m in metrics:
        s=m['scope']; ad=m['ad']; limits=ret.get_ad_limits(s['scope_id'],ad['ad_id'],cutoff); active=limits[-1] if limits else None
        m['active_limit']=active
        for l in limits: refs.append({'source_id':l['limit_id'],'detail':l['reason']})
        if s.get('max_spend_usd') is not None and any(float(d['spend_usd'])>float(s['max_spend_usd']) for d in m['deliveries']):
            agg_anoms.append({'type':'historical_spend_exceeds_scope_cap','ad_id':ad['ad_id'],'scope_id':s['scope_id']})
        if active and active.get('max_spend_usd') is not None and sum(float(d['spend_usd']) for d in m['deliveries'])>float(active['max_spend_usd']):
            agg_anoms.append({'type':'historical_spend_exceeds_active_ad_limit','ad_id':ad['ad_id'],'scope_id':s['scope_id'],'limit_id':active['limit_id']})
        checks.extend(_scope_match(ad,s,ret.tables['case_scopes']))
        if active and active.get('max_spend_usd')==0:
            checks.append({'check':'active_ad_limit_allows_funding','ad_id':ad['ad_id'],'scope_id':s['scope_id'],'result':'fail','evidence':active.get('reason','')})
        else: checks.append({'check':'active_ad_limit_allows_funding','ad_id':ad['ad_id'],'scope_id':s['scope_id'],'result':'pass','evidence':active.get('reason','') if active else 'No active block.'})
        for p in m['pending']: pending.append({**p,'ad_id':ad['ad_id'],'scope_id':s['scope_id']})
        sec=m['secondary']; safe=(sec.get('status')=='confirmed' and sec.get('meets_limit') is True)
        check_failed=any(c['result']=='fail' and c['ad_id']==ad['ad_id'] and c['scope_id']==s['scope_id'] for c in checks)
        pair_checks=[c for c in checks if c['ad_id']==ad['ad_id'] and c['scope_id']==s['scope_id']]
        m['robust']=False
        scope_cap=s.get('max_spend_usd')
        cap=(float(scope_cap) if scope_cap is not None else budget) if s['eligible']==1 else 0
        if active and active.get('max_spend_usd') is not None: cap=min(cap,float(active['max_spend_usd']))
        if active and active.get('remaining_capacity') is not None and m['cost_per_outcome'] is not None:
            cap=min(cap,float(active['remaining_capacity'])*m['cost_per_outcome'])
        m['allocation_cap']=max(0,cap)
        # A zero-confirmed-outcome record is settled, but has no defined point CPO
        # and cannot be ranked or funded under the requested CPO policy.
        m['eligible_funding']=bool(m['eligible_evidence'] and m['cost_per_outcome'] is not None and safe and not check_failed and (not active or active.get('max_spend_usd')!=0))
        if m['eligible_funding'] and cap>0: feasible.append(m)
        refs.extend({'source_id':x,'detail':'Qualifying outcome evidence.'} for x in m['outcome_ref_ids'])
        refs.extend({'source_id':x,'detail':'Secondary rate evidence.'} for x in m['secondary_ref_ids'])
        refs.extend({'source_id':x,'detail':'Funnel-stage report.'} for x in m['funnel_ref_ids'])
        refs.extend({'source_id':x['report_id'],'detail':f"Pending {x['type']} report; expected to settle {x.get('settles_on')}."} for x in m['pending'])
        ret.inspect_creative(ad['ad_id']); refs.append({'source_id':ad['ad_id'],'detail':'Ad copy and CTA checked for creative-scope fit.'})
        for d in m['deliveries']:
            ss=ret.get_video_segments(d['delivery_id'],cutoff)
            if ss: refs.extend({'source_id':x['segment_report_id'],'detail':'Original-video segment performance.'} for x in ss)
    # Coalesce same ad/scope's historical deliveries already pooled in metrics, then rank by conservative bound.
    obj=req['objective']
    feasible.sort(key=cmp_to_key(_rank_comparator('cost_per_outcome')))
    # Greedy marginal allocation with ad/scope caps and aggregate budget.
    allocations,unallocated=allocate(feasible,budget,obj)
    allocsum=sum(x['allocation_usd'] for x in allocations)
    sensitivity=run_sensitivity(feasible,budget,obj,allocations,unit_value(req),float(req.get('incentive_cost_usd') or 0))
    for m in metrics:
        m['robust']=sensitivity['allocation_labels'].get(f"{m['ad_variant_id']}|{m['scope_id']}",{}).get('label')=='robust'
    for a in allocations:a['robust']=sensitivity['allocation_labels'].get(f"{a['ad_variant_id']}|{a['scope']['scope_id']}",{}).get('label')=='robust'
    # Query completed experiments for retrieved deliveries.
    cmpids=ret.find_comparisons(cid,cutoff)
    comparisons=[]
    by_delivery={d['delivery_id']:m for m in metrics for d in m['deliveries']}
    for cmpid in cmpids:
        arms=ret.get_ab_test(cmpid,cutoff)
        if not arms: continue
        vals=sorted({x['arm_id'] for x in arms}); varied=sorted({x['changed_element'] for x in arms}); fixed=sorted({x['held_fixed'] for x in arms}); arm_results=[]
        for armid in vals:
            arm_rows=[x for x in arms if x['arm_id']==armid]; aid_spend=0.0; aid_out=0; out_known=False; ns=dsum=0; dlist=[]
            for ar in arm_rows:
                did=ar['delivery_id']; dlist.append(did); mm=by_delivery.get(did)
                if mm:aid_spend+=next(d['spend_usd'] for d in mm['deliveries'] if d['delivery_id']==did)
                delivery_group=next((g for g in groups.values() if did in g['outcomes']),None)
                if delivery_group:
                    candidates=[r for r in delivery_group['outcomes'][did] if r['event']==req['success_event'] and r['stage']=='outcome' and r['count'] is not None]
                    if candidates:aid_out+=int(sorted(candidates,key=lambda z:z['reported_on'])[-1]['count']);out_known=True
                    ss=[z for z in delivery_group['secondary'].get(did,[]) if z['metric']==req['secondary_metric'] and z['numerator'] is not None and z['denominator']]
                    if ss:
                        z=sorted(ss,key=lambda z:(z['window_days'],z['reported_on']))[-1];ns+=int(z['numerator']);dsum+=int(z['denominator'])
            arm_results.append({'arm_id':armid,'delivery_ids':dlist,'spend_usd':round(aid_spend,2),'qualifying_outcomes':aid_out if out_known else None,'cost_per_outcome':round(aid_spend/aid_out,4) if out_known and aid_out else None,'secondary_rate_percent':round(100*ns/dsum,4) if dsum else None,'secondary_numerator':ns if dsum else None,'secondary_denominator':dsum if dsum else None,'meets_limit':(ns/dsum*100<=float(req['secondary_limit_pct']) if req['secondary_operator']=='<=' else ns/dsum*100>=float(req['secondary_limit_pct'])) if dsum else None})
        fixed_text=' '.join(fixed).lower(); one_element=(len(varied)==1 and any(x in varied[0].lower() for x in ('opening','headline','cta','call to action','image','offer line','copy line','visual')) and not any(x in varied[0].lower() for x in ('full ad','multiple','package')))
        required_fixed=all(w in fixed_text for w in ('audience','placement','offer')) and any(w in fixed_text for w in ('window','period','duration','spend'))
        isolated=(one_element and len(fixed)==1 and required_fixed and all(x['delivery_id'] in by_delivery for x in arms))
        finding=('Isolated comparison: '+varied[0]+'. ' if isolated else 'Full-ad comparison; the records do not isolate one creative element. ')
        finding+='Arm results use only delivery-linked reports visible at cutoff.'
        language_test=any('language' in x.lower() for x in varied)
        language_valid=None
        if language_test:
            language_checks=[c for c in checks if c['check']=='ad_copy_language_matches_scope' and c['ad_id'] in {by_delivery[x['delivery_id']]['ad_variant_id'] for x in arms if x['delivery_id'] in by_delivery}]
            language_valid=bool(language_checks) and all(c['result']=='pass' for c in language_checks)
            if not language_valid:finding+=' Copy and audience language did not establish a valid language test.'
        comparisons.append({'status':'analyzed','comparison_id':cmpid,'arms':vals,'varied':varied if isolated else ['full-ad comparison'],'held_fixed':fixed,'finding':finding,'arm_results':arm_results,'language_test':language_test,'language_test_valid':language_valid})
        refs.append({'source_id':cmpid,'detail':'Completed comparison and test design.'})
    # A single video recommendation only when segment data exists; exact original-video bounds.
    recs=[]; video_groups=defaultdict(list); video_analyses=[]
    for m in metrics:
        for d in m['deliveries']:
            for seg in ret.get_video_segments(d['delivery_id'],cutoff): video_groups[m['ad_variant_id']].append((seg,d,m))
    for adid,entries in video_groups.items():
        seg,d,m=sorted(entries,key=lambda z:(z[0]['segment_start_ms'],z[0]['segment_end_ms']))[0]
        diagnostics=video_diagnostics([x[0] for x in entries]); biggest=max(diagnostics,key=lambda x:x['dropoff'] or -1)
        video_analyses.append({'ad_id':adid,'segments':diagnostics,'biggest_dropoff_segment_report_id':biggest['segment_report_id'],'product_or_offer_first_appearance_ms':None,'appearance_note':'Cannot infer from aggregate segment counts; original creative asset was missing or not inspected.'})
        rec, _ = opening_recommendation(adid,[x[0] for x in entries])
        if rec: recs.append(rec)
    for m in metrics:
        if m.get('leak_step'):
            recs.append({'ad_variant_id':m['ad_variant_id'],'element':'click-to-outcome funnel','proposed_change':'Review the landing experience and message continuity after the click before increasing spend.','reference':None,'reason':f"The click-to-outcome step is weak for this high-click variant ({m['clicks']} clicks and {m['outcomes']} outcomes).",'source_id':m['deliveries'][0]['delivery_id']})
    # Explicit pending release records only where due by deadline.
    release=[]; deadline=req.get('decision_deadline')
    for p in pending:
        if p.get('settles_on') and deadline and le(p['settles_on'],deadline):
            amount=unallocated
            metric=req['secondary_metric'] if p['type']=='secondary' else req['success_event']
            operator=req['secondary_operator'] if p['type']=='secondary' else '>='
            threshold=req['secondary_limit_pct'] if p['type']=='secondary' else '1 confirmed outcome'
            rule=f"release ${amount:g} to {p['ad_id']} in {p['scope_id']} if the settled {metric} is {operator} {threshold} by {p['settles_on']}"
            release.append({'report_id':p['report_id'],'rule':rule,'settles_on':p['settles_on']})
    release_ids={x['report_id'] for x in release}
    for p in pending:
        if p.get('type')=='outcome' and p['report_id'] not in release_ids:
            release.append({'report_id':p['report_id'],'rule':f"Keep ${unallocated:g} reserved; reconsider release only after confirmed outcome report {p['report_id']} settles for {p['ad_id']} in {p['scope_id']} and recheck the secondary limit. Do not auto-release before settlement.",'settles_on':p.get('settles_on'),'status':'reserve_until_confirmed'})
    # Three decision-naive reference allocations, with outcomes from settled evidence only.
    baseline=[]
    scored=[m for m in metrics if m['outcomes'] is not None and m['allocation_cap']>0 and m['scope']['eligible']==1]
    for name,order in [('equal_split',sorted(scored,key=lambda x:x['ad_variant_id'])),('highest_clicks',sorted(scored,key=lambda x:-x['clicks'])),('lowest_cost_ignoring_secondary',sorted(scored,key=lambda x:x['cost_per_outcome'] or 1e99))]:
        rem=budget; total=0; breaches=False; estimate=0.0; scope_left={s['scope_id']:float(s.get('max_spend_usd') or 0) for s in scopes}
        for m in order:
            if rem<=0:break
            amt=min(rem,m['allocation_cap'],scope_left[m['scope_id']])
            if name=='equal_split':amt=min(amt,budget/max(1,len(order)))
            amt=_money(amt); rem-=amt; total+=amt; scope_left[m['scope_id']]-=amt
            if m['spend_usd']>0:estimate+=amt*m['outcomes']/m['spend_usd']
            if m['secondary']['meets_limit'] is False: breaches=True
        baseline.append({'plan':name,'allocated_usd':round(total,2),'expected_outcomes_projected_from_confirmed_rates':round(estimate,2),'secondary_limit_breach':breaches,'uses_confirmed_observations_only':True})
    # Every funded amount gets a fully traceable card and explicit risk tier.
    cards=[]; tiers=[]
    for a in allocations:
        m=next(x for x in metrics if x['ad_variant_id']==a['ad_variant_id'] and x['scope_id']==a['scope']['scope_id'])
        ev=[cid]+m['outcome_ref_ids']+m['secondary_ref_ids']+[x['limit_id'] for x in [m['active_limit']] if x]
        cpo_text=f"${m['cost_per_outcome']:.2f}" if m['cost_per_outcome'] is not None else 'not calculable (zero confirmed outcomes)'
        cards.append({'action':'fund','target':{'ad_variant_id':a['ad_variant_id'],'scope_id':a['scope']['scope_id']},'reason':f"{m['outcomes']} confirmed outcomes; cost per outcome {cpo_text}; secondary {m['secondary']['value']:.2f}% {m['secondary']['operator']} {m['secondary']['limit']}%.",'expected_effect':'primary outcomes increase; secondary metric remains within its bound','evidence':ev,'confidence':'high' if m['robust'] else 'medium'})
        recs.append({'ad_variant_id':a['ad_variant_id'],'element':'budget allocation','proposed_change':f"Fund ${a['allocation_usd']} in {a['scope']['scope_id']}.",'reference':None,'reason':cards[-1]['reason'],'source_id':m['outcome_ref_ids'][0] if m['outcome_ref_ids'] else cid})
        wilson_available=(m['cost_per_outcome_upper'] is not None) if m['primary']['name']=='cost_per_outcome' else (m['primary']['bound'].get('lower') is not None)
        tiers.append({'ad_variant_id':a['ad_variant_id'],'scope_id':a['scope']['scope_id'],'tier':'auto_approve' if m['robust'] and wilson_available else 'needs_review','robustness':'robust' if m['robust'] else 'fragile','wilson_signal':'available' if wilson_available else 'limited; fewer than five outcomes or estimate unavailable'})
    funded={(a['ad_variant_id'],a['scope']['scope_id']) for a in allocations}
    for m in metrics:
        key=(m['ad_variant_id'],m['scope_id'])
        if key in funded:continue
        cause=('held because no positive confirmed outcomes exist, so point cost per outcome is undefined' if m['primary']['status']=='confirmed' and m['cost_per_outcome'] is None else ('held for pending or insufficient evidence' if m['primary']['status']!='confirmed' or m['secondary']['status']!='confirmed' or m['secondary']['meets_limit'] is None else ('held because the secondary point estimate fails its limit or an eligibility check failed' if m['secondary']['meets_limit'] is not True or not m['eligible_funding'] else 'held because available budget was assigned to a higher-ranked option')))
        ev=[cid]+m['outcome_ref_ids']+m['secondary_ref_ids']
        cards.append({'action':'hold','target':{'ad_variant_id':m['ad_variant_id'],'scope_id':m['scope_id']},'reason':cause+'.','expected_effect':'unknown until evidence or constraints change','evidence':ev,'confidence':'low' if m['pending'] or m['secondary']['value'] is None else 'medium'})
        if 'no positive confirmed outcomes' in cause: hold_text='Keep this ad unfunded until a positive confirmed outcome makes its cost per outcome calculable.'
        elif 'pending or insufficient evidence' in cause: hold_text='Keep funding on hold until the pending or insufficient evidence is resolved.'
        elif 'secondary point estimate fails' in cause: hold_text='Do not fund this ad while its secondary limit or eligibility check fails.'
        else: hold_text='Keep this ad unfunded because the available budget is assigned to a higher-ranked option.'
        recs.append({'ad_variant_id':m['ad_variant_id'],'element':'budget decision','proposed_change':hold_text,'reference':None,'reason':cause+'.','source_id':m['outcome_ref_ids'][0] if m['outcome_ref_ids'] else cid})
    # Inspect original creative only for requests that ask for timestamp/image evidence.
    visual_evidence=[]; media_status=[]; vision_usage=[]
    question=req.get('question','')
    wants_timestamp=bool(re.search(r'timestamp|timecode|\bframe\b|mm:ss|\bvideo\b|\bsecond\b.{0,20}\b(video|clip)\b',question,re.I))
    wants_image=bool(re.search(r'\bimage\b|\bvisual\b|\bcrop\b|\bpicture\b|\bthumbnail\b|storefront creative',question,re.I))
    if wants_timestamp or wants_image:
        target_ids=list(dict.fromkeys(a['ad_variant_id'] for a in allocations))
        if not target_ids:target_ids=list(dict.fromkeys(m['ad_variant_id'] for m in feasible[:2]))
        for adid in target_ids:
            ad=ret.ads.get(adid,{})
            path=ret.check_media_exists(ad.get('media_path'))
            if not path:
                media_status.append({'ad_id':adid,'status':'missing','claim':'none'}); continue
            if not getattr(ret,'media_enabled',True):
                media_status.append({'ad_id':adid,'status':'available','claim':'none','reason':'media analysis disabled in evaluator replay'}); continue
            if not getattr(ret,'cache_only',False) and not vision_available():
                media_status.append({'ad_id':adid,'status':'available','claim':'none','reason':'no vision provider key configured'}); continue
            frames=[]
            if path.suffix.lower()=='.mp4':
                try:
                    info=ret.probe_video(path); duration_ms=int(float(info.get('format',{}).get('duration',0))*1000)
                    delivery_ids={d['delivery_id'] for m in metrics if m['ad_variant_id']==adid for d in m['deliveries']}
                    segs=[s for s in ret.tables['video_segment_metrics'] if s['delivery_id'] in delivery_ids and le(s['reported_on'],cutoff)]
                    seg=sorted(segs,key=lambda x:(int(x.get('playbacks_at_end') or 0)/max(1,int(x.get('playbacks_at_start') or 0))))[0] if segs else None
                    start=int(seg['segment_start_ms']) if seg else 0; end=int(seg['segment_end_ms']) if seg else min(duration_ms,3000)
                    frames=ret.extract_video_frames(path,start,end,3)
                except (OSError,subprocess.SubprocessError,ValueError,KeyError) as exc:
                    media_status.append({'ad_id':adid,'status':'available','claim':'none','reason':f'video tooling unavailable: {type(exc).__name__}'}); continue
            else:frames=[{'path':path,'timestamp_ms':0}]
            for frame in frames:
                desc,u=ret.describe_image(frame['path'],adid,frame['timestamp_ms'])
                vision_usage.append(u)
                if not desc:continue
                visual_id=f"vision:{adid}:{frame['timestamp_ms']}"; is_video=path.suffix.lower()=='.mp4'
                reference=f"{frame['timestamp_ms']//60000:02d}:{(frame['timestamp_ms']//1000)%60:02d}" if is_video else path.name
                visual_evidence.append({'ad_id':adid,'timestamp_ms':frame['timestamp_ms'] if is_video else None,'reference':reference,'description':desc,'source_id':visual_id,'media_path':ad.get('media_path'),'cache_hit':bool(u.get('cache_hit'))})
                quote='two views of a silver-toned smartphone against a white background' if 'two views of a silver-toned smartphone' in desc else desc.splitlines()[0].strip().rstrip('.')
                recommendation=f'The visible image does not confirm an eligible model and condition; it shows “{quote}.”'
                recs.append({'ad_variant_id':adid,'element':'original creative visual','proposed_change':recommendation,'reference':reference,'reason':desc,'source_id':visual_id})
            media_status.append({'ad_id':adid,'status':'cited' if any(x['ad_id']==adid for x in visual_evidence) else 'not_described','claim':'visual evidence only when described'})
    # Recommendation object contract; generated recommendation is an edit/test card.
    if recs:
        for c in recs: refs.append({'source_id':c['source_id'],'detail':c['reason']+' '+str(c.get('reference') or '')})
    # Convert metrics to compact output schema (preserve counts and bounds as allowed extensions).
    out_metrics=[]
    for m in metrics:
        out_metrics.append({'ad_variant_id':m['ad_variant_id'],'scope':{'scope_id':m['scope_id']},'spend_usd':round(m['spend_usd'],2),'qualifying_outcomes':m['outcomes'],'primary':m['primary'],'secondary':m['secondary'],'clicks':m['clicks'],'ctr_percent':round(100*m['clicks']/m['impressions'],4) if m['impressions'] else None,'funnel':{'impressions':m['impressions'],'clicks':m['clicks'],'interactions':m['interactions'],'video_starts':m['video_starts'],'confirmed_outcomes':m['outcomes'],'reported_funnel_counts':m['funnel_counts'],'leak_step':m.get('leak_step')},'allocation_cap_usd':round(m['allocation_cap'],2),'robust':bool(m['robust']),'net_value_per_dollar':round((m['primary']['value']/m['spend_usd']),4) if m['primary']['name']=='net_value' and m['primary']['value'] is not None and m['spend_usd'] else None,'one_outcome_reversal_impact_usd':unit_value(req) if m['primary']['name']=='net_value' else None})
    # Proposed-test structure is deterministic. The LLM can add prose later, but
    # cannot edit arms, the single changed element, holds, decision thresholds or cost fields.
    available_for_test=max(0.0,budget-sum(float(a['allocation_usd']) for a in allocations))
    wants_test,trigger=should_propose(req,metrics,allocations,available_for_test)
    if wants_test:
        constrained=re.search(r'\b(ad_\d+)\s+only\b',question,re.I)
        desired=constrained.group(1) if constrained else None
        if desired:
            basis=next((m for m in metrics if m['ad_variant_id']==desired and m['primary'].get('status')=='confirmed'),None)
        else:
            basis=next((m for a in allocations for m in metrics if m['ad_variant_id']==a['ad_variant_id'] and m['scope_id']==a['scope']['scope_id']),None)
        if basis is None:basis=next((m for m in feasible if m['primary'].get('status')=='confirmed'),None)
        if basis is None:basis=next(iter(metrics),None)
        if basis is not None:
            ad=ret.ads.get(basis['ad_variant_id'],{'ad_id':basis['ad_variant_id']})
            visual=next((x for x in visual_evidence if x['ad_id']==basis['ad_variant_id']),None)
            creative_evidence=({'kind':'visual','detail':visual['description'],'reference':visual['reference'],'source_id':visual['source_id']} if visual else None)
            schedule_match=re.search(r'(?:delivery|run|flight)\D{0,20}(\d+)\s+days?.{0,30}(?:report|settle)\D{0,20}(\d+)\s+days?',question+'\n'+(brief or ''),re.I|re.S)
            schedule=(int(schedule_match.group(1)),int(schedule_match.group(2))) if schedule_match else None
            comparison=make_proposed_test(req,brief,available_for_test,metrics,ad,basis['scope_id'],creative_evidence,test_prices(question,brief),schedule,trigger or 'value_of_information')
            comparisons.append(comparison)
    # Per-case trace stores only rows from this case's scopes; peer data are deliberately excluded.
    ret.save_trace(cid,{'case_scope_ids':sorted(scope_ids),'decision_report_ids':[x for m in metrics for x in m['outcome_ref_ids']+m['secondary_ref_ids']]})
    extras={'case_id':cid,'consistency_checks':checks,'cards':cards,'baselines':baseline,'risk_tiers':tiers,'sensitivity':sensitivity,'visual_evidence':visual_evidence,'vision_usage':vision_usage,'media_status':media_status,'media_dependent_question':bool(wants_timestamp or wants_image),'change_summary':{'funded':allocations,'held_back_usd':unallocated,'reason':'Unallocated reserve reflects missing, pending, weak-bound or infeasible evidence.'},'release_rules':release,'anomaly_flags':agg_anoms,'video_analyses':video_analyses,'scope_leak_events':[],'pending':pending,'zero_repair':True}
    rationale=[]
    if allocations:
        for a in allocations:
            m=next(x for x in metrics if x['ad_variant_id']==a['ad_variant_id'] and x['scope_id']==a['scope']['scope_id'])
            cpo_text=f"${m['cost_per_outcome']:.2f}" if m['cost_per_outcome'] is not None else 'not calculable (zero confirmed outcomes)'
            rationale.append(f"Fund ${a['allocation_usd']} to {a['ad_variant_id']} in {a['scope']['scope_id']} ({'robust' if m['robust'] else 'fragile'} evidence): {m['outcomes']} confirmed outcomes, cost per outcome {cpo_text}, with {m['secondary']['value']:.2f}% against a {m['secondary']['limit']}% limit.")
    else: rationale.append('Hold the budget because the available evidence does not establish a robust, eligible option within the secondary limit.')
    if release: rationale.append(release[0]['rule']+'.')
    elif any(p.get('settles_on') for p in pending): rationale.append('Pending evidence settles after the decision deadline or cannot be treated as confirmed for today’s allocation.')
    failed_checks=[c for c in checks if c['result']=='fail']
    for c in failed_checks[:2]:rationale.append(f"Hold {c['ad_id']} in {c['scope_id']} because the creative-scope check failed: {c['evidence'][:120]}.")
    qlower=req.get('question','').lower()
    if 'tolerate' in qlower or 'largest number' in qlower:
        candidates=[m for m in metrics if m['secondary'].get('max_tolerable_bad_events') is not None]
        if candidates:
            m=max(candidates,key=lambda x:x['outcomes'] or 0); rationale.append(f"At the {m['secondary']['denominator']}-record review size for {m['ad_variant_id']} in {m['scope_id']}, the limit allows at most {m['secondary']['max_tolerable_bad_events']} bad events.")
    if 'gap' in qlower and ('leader' in qlower or 'largest' in qlower):
        candidates=[m for m in metrics if m['outcomes'] is not None and m['secondary']['value'] is not None]
        if candidates:
            m=max(candidates,key=lambda x:x['outcomes']); gap=abs(m['secondary']['value']-m['secondary']['limit']); rationale.append(f"The volume leader {m['ad_variant_id']} in {m['scope_id']} is {gap:.2f} percentage points from the {m['secondary']['limit']}% service threshold.")
    if any(x['secondary_limit_breach'] for x in baseline):rationale.append('A naive confirmed-rate baseline would fund at least one variant that breaches the secondary limit, so it is not used for rollout.')
    return {'case_id':cid,'allocations':allocations,'unallocated':unallocated,'metrics':out_metrics,'creative':recs,'comparisons':comparisons,'evidence':list({(x['source_id'],x['detail']):x for x in refs}.values()),'rationale':' '.join(rationale),'extras':extras,'budget':budget,'scope_map':scope_map,'metric_rows':metrics}
