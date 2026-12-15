"""Independent funding-cap audit against the raw SQLite databases."""
from __future__ import annotations
import csv,json
import sys
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.retrieval import read_table,le

def audit(data:Path,output:Path)->dict:
    tables={name:read_table(data,name) for name in ('case_scopes','ads','delivery_report','outcome_reports','ad_limits')}
    scopes={x['scope_id']:x for x in tables['case_scopes']};ads={x['ad_id']:x for x in tables['ads']}
    requests={x['case_id']:x for x in csv.DictReader(open(data/'marketing_requests.csv',encoding='utf-8-sig',newline=''))}
    outcomes_by_delivery=defaultdict(list)
    for x in tables['outcome_reports']:outcomes_by_delivery[x['delivery_id']].append(x)
    limits_by_pair=defaultdict(list)
    for x in tables['ad_limits']:limits_by_pair[(x['scope_id'],x['ad_id'])].append(x)
    deliveries_by_pair=defaultdict(list)
    for x in tables['delivery_report']:deliveries_by_pair[(x['scope_id'],x['ad_id'])].append(x)
    rows=list(csv.DictReader(open(output,encoding='utf-8-sig',newline='')))
    counts=defaultdict(int);examples=[]
    for row in rows:
        req=requests[row['case_id']]
        for alloc in json.loads(row['allocations_json']):
            sid=alloc['scope']['scope_id'];aid=alloc['ad_variant_id'];scope=scopes[sid];amount=float(alloc['allocation_usd'])
            counts['funded allocations']+=1
            if scope.get('eligible')!=1:counts['funded ineligible scopes']+=1
            scope_cap=scope.get('max_spend_usd')
            if scope_cap is None:counts['funded allocations in NULL-cap scopes']+=1
            elif float(scope_cap)==0:counts['funded allocations in zero-cap scopes']+=1
            elif amount>float(scope_cap)+1e-9:counts['scope-cap breaches']+=1
            active=[x for x in limits_by_pair[(sid,aid)] if le(x.get('effective_on'),req['as_of']) and le(x.get('reported_on'),req['as_of'])]
            limit=max(active,key=lambda x:(x.get('effective_on') or '',x.get('reported_on') or '')) if active else None
            if not limit:continue
            if limit.get('max_spend_usd') is not None:
                if float(limit['max_spend_usd'])==0:counts['funded active zero ad-limit pairs']+=1
                elif amount>float(limit['max_spend_usd'])+1e-9:counts['ad max-spend breaches']+=1
            remaining=limit.get('remaining_capacity')
            if remaining is not None:
                counts['funded allocations with remaining-capacity ceiling']+=1
                ds=[d for d in deliveries_by_pair[(sid,aid)] if le(d.get('delivery_date'),req['as_of']) and ads.get(aid,{}).get('campaign_id')==req.get('campaign_id')]
                spend=sum(float(d['spend_usd']) for d in ds);confirmed=0
                for d in ds:
                    eligible=[x for x in outcomes_by_delivery[d['delivery_id']] if x.get('event')==req.get('success_event') and x.get('stage')=='outcome' and x.get('count') is not None and le(x.get('reported_on'),req['as_of'])]
                    if not eligible:continue
                    def quality(x):
                        definition=(x.get('measurement_definition') or '').lower()
                        if any(w in definition for w in ('review still open','provisional','dashboard placeholder','not reconciled')):return 0
                        if any(w in definition for w in ('final','reconcil','deduplicat','retained')):return 2
                        return 1
                    selected=sorted(eligible,key=lambda x:(quality(x),x['reported_on']))[-1]
                    confirmed+=int(selected['count'])
                if not confirmed:counts['remaining-capacity checks lacking confirmed CPO']+=1
                else:
                    cpo=spend/confirmed;ceiling=float(remaining)*cpo
                    counts['raw remaining-capacity ceiling checks']+=1
                    if amount>ceiling+1e-8:
                        counts['remaining-capacity spend-ceiling breaches']+=1
                        examples.append({'case_id':row['case_id'],'ad_id':aid,'scope_id':sid,'allocation_usd':amount,'raw_spend_ceiling_usd':ceiling})
    eligible_zero=[x for x in tables['case_scopes'] if x.get('eligible')==1 and x.get('max_spend_usd') is not None and float(x['max_spend_usd'])==0]
    null_eligible=[x for x in tables['case_scopes'] if x.get('eligible')==1 and x.get('max_spend_usd') is None]
    ineligible=[x for x in tables['case_scopes'] if x.get('eligible')!=1]
    ad_zero=[x for x in tables['ad_limits'] if x.get('max_spend_usd') is not None and float(x['max_spend_usd'])==0]
    remaining_rows=[x for x in tables['ad_limits'] if x.get('remaining_capacity') is not None]
    scope_allocations=defaultdict(int)
    for row in rows:
        for alloc in json.loads(row['allocations_json']):scope_allocations[alloc['scope']['scope_id']]+=1
    return {'cases':len(rows),'funded_allocations':counts['funded allocations'],'eligible_null_cap_scope_rows':len(null_eligible),'eligible_zero_cap_scope_rows':len(eligible_zero),'ineligible_scope_rows':len(ineligible),'funded_allocations_in_null_cap_scopes':counts['funded allocations in NULL-cap scopes'],'unique_funded_null_cap_scopes':sum(scope_allocations[x['scope_id']]>0 for x in null_eligible),'funded_allocations_in_zero_cap_scopes':counts['funded allocations in zero-cap scopes'],'funded_ineligible_scopes':counts['funded ineligible scopes'],'scope_cap_breaches':counts['scope-cap breaches'],'raw_ad_limit_zero_cap_rows':len(ad_zero),'funded_active_zero_ad_limit_pairs':counts['funded active zero ad-limit pairs'],'ad_max_spend_breaches':counts['ad max-spend breaches'],'raw_ad_limit_remaining_capacity_rows':len(remaining_rows),'funded_allocations_with_remaining_capacity_ceiling':counts['funded allocations with remaining-capacity ceiling'],'raw_remaining_capacity_ceiling_checks':counts['raw remaining-capacity ceiling checks'],'remaining_capacity_checks_lacking_confirmed_cpo':counts['remaining-capacity checks lacking confirmed CPO'],'remaining_capacity_spend_ceiling_breaches':counts['remaining-capacity spend-ceiling breaches'],'ceiling_formula':'spend cap = remaining_capacity (outcome units) times independently recomputed raw spend / confirmed outcomes','breach_examples':examples[:5]}

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('dataset'));p.add_argument('--output',type=Path,default=Path('output.csv'));a=p.parse_args();print(json.dumps(audit(a.data.resolve(),a.output.resolve()),indent=2))
