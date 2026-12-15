"""Creative/scope checks and safe video segment diagnostics."""
from __future__ import annotations
import re

def consistency(ad,scope,all_scopes):
    text=' '.join(str(ad.get(k) or '') for k in ('ad_copy','cta')).lower(); lang=(scope.get('language') or '').lower(); checks=[]
    patterns={'en':r'\b(the|and|your|order|shop|book|with)\b','es':r'\b(el|la|para|con|pedido)\b','fr':r'\b(le|la|pour|avec|commande)\b','de':r'\b(der|die|das|und|mit|bestellen)\b','pt':r'\b(o|a|para|com|pedido)\b'}
    alias={'english':'en','en-us':'en','en-gb':'en','spanish':'es','french':'fr','german':'de','portuguese':'pt'}; target=alias.get(lang,lang.split('-')[0])
    detected=[k for k,p in patterns.items() if len(re.findall(p,text))>=2]
    result='unclear' if not detected else ('pass' if target in detected else 'fail')
    checks.append({'check':'copy_language_vs_scope','ad_id':ad['ad_id'],'scope_id':scope['scope_id'],'result':result,'evidence':(ad.get('ad_copy') or '')[:240]})
    foreign=[]
    for other in all_scopes:
        if other['scope_id']==scope['scope_id']:continue
        for place in (other.get('region'),other.get('country')):
            if place and len(place)>2 and place.lower() in text:foreign.append(place)
    checks.append({'check':'market_names_vs_scope','ad_id':ad['ad_id'],'scope_id':scope['scope_id'],'result':'fail' if foreign else 'unclear','evidence':(ad.get('ad_copy') or ad.get('cta') or '')[:240]})
    checks.append({'check':'cta_audience_placement_fit','ad_id':ad['ad_id'],'scope_id':scope['scope_id'],'result':'unclear','evidence':ad.get('cta') or ''})
    return checks

def video_diagnostics(segments):
    out=[]
    for s in sorted(segments,key=lambda x:x['segment_start_ms']):
        start=int(s['playbacks_at_start']); end=int(s['playbacks_at_end']); retain=end/start if start else None
        out.append({'segment_report_id':s['segment_report_id'],'start_ms':s['segment_start_ms'],'end_ms':s['segment_end_ms'],'retention':round(retain,4) if retain is not None else None,'cta_clicks':s.get('cta_clicks'),'dropoff':round(1-retain,4) if retain is not None else None})
    return out

def mmss(ms):return f'{int(ms)//60000:02d}:{(int(ms)//1000)%60:02d}'

def opening_recommendation(ad_id,segments):
    diag=video_diagnostics(segments)
    if not diag:return None,diag
    best=max(diag,key=lambda x:(x['retention'] or -1,x['cta_clicks'] or -1))
    rec={'ad_variant_id':ad_id,'element':'video opening','proposed_change':'Test opening with the highest-retention measured segment while keeping the offer, copy, audience, placement and window fixed.','reference':mmss(best['start_ms'])+'–'+mmss(best['end_ms']),'reason':f"The referenced segment retained {best['retention']*100:.1f}% of viewers and generated {best['cta_clicks'] or 0} CTA clicks.",'source_id':best['segment_report_id']}
    return rec,diag
