"""Run the 37 development cases and compare them with sample_output.csv."""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.planner import plan_case
from src.retrieval import Retriever

def rows(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def allocation_jaccard(left,right):
    union=left|right
    return len(left&right)/len(union) if union else 1.0

def run(data:Path):
    requests=rows(data/'sample_marketing_requests.csv'); reference={x['case_id']:x for x in rows(data/'sample_output.csv')}
    exact=0; pair_exact=0; overlap=[]; metric_total=metric_match=0; differences=[]; reasons={}; examples=[]
    generated_unallocated=reference_unallocated=total_budget=0; current_no_funding=reference_no_funding=0
    for req in requests:
        # Sample allocation comparison is intentionally provider-free: vision is
        # irrelevant to allocation and must never consult credentials here.
        ret=Retriever(data); ret.cache_only=True; ret.media_enabled=False
        ret.get_request(req['case_id']); got=plan_case(req,ret); ref=reference[req['case_id']]
        total_budget+=float(req.get('budget_usd') or 0); generated_unallocated+=float(got['unallocated']); reference_unallocated+=float(ref['unallocated_budget_usd'])
        current_no_funding+=not bool(got['allocations']); reference_no_funding+=not bool(json.loads(ref['allocations_json']))
        a={(x['ad_variant_id'],x['scope']['scope_id']) for x in got['allocations']}; b={(x['ad_variant_id'],x['scope']['scope_id']) for x in json.loads(ref['allocations_json'])}
        pair_exact+=a==b
        current_amounts={(x['ad_variant_id'],x['scope']['scope_id']):float(x['allocation_usd']) for x in got['allocations']}
        sample_amounts={(x['ad_variant_id'],x['scope']['scope_id']):float(x['allocation_usd']) for x in json.loads(ref['allocations_json'])}
        amounts_exact=current_amounts==sample_amounts; exact+=amounts_exact; overlap.append(allocation_jaccard(a,b))
        gm={(x['ad_variant_id'],x['scope']['scope_id']):x for x in got['metrics']}; rm={(x['ad_variant_id'],x['scope']['scope_id']):x for x in json.loads(ref['decision_metrics_json'])}
        for key in set(gm)&set(rm):
            for field in ('primary','secondary'):
                x=gm[key].get(field,{}).get('value'); y=rm[key].get(field,{}).get('value')
                if x is not None and y is not None:
                    metric_total+=1; metric_match+=abs(float(x)-float(y))<=.01
        if not amounts_exact:
            reasons_by_pair=[]
            for aid,sid in sorted(b-a):
                m=next((x for x in got['metric_rows'] if x['ad_variant_id']==aid and x['scope_id']==sid),None)
                if not m:reasons_by_pair.append('no retrieved pair');continue
                if m['primary']['status']!='confirmed':reasons_by_pair.append('outcomes not confirmed by cutoff')
                elif m['secondary']['status']!='confirmed':reasons_by_pair.append('secondary report not settled for required window')
                elif m['secondary']['meets_limit'] is not True:reasons_by_pair.append('secondary point estimate fails the limit')
                elif not m['eligible_funding']:
                    fails=[c for c in got['extras']['consistency_checks'] if c.get('ad_id')==aid and c.get('scope_id')==sid and c.get('result')=='fail']
                    active=next((c for c in fails if c['check']=='active_ad_limit_allows_funding'),None)
                    market=next((c for c in fails if c['check']=='creative_market_matches_scope'),None)
                    if active:reasons_by_pair.append(f"active ad limit blocks {aid}/{sid}: {active.get('evidence') or 'allocation cap'}")
                    elif market:reasons_by_pair.append(f"creative market mismatch for {aid}/{sid}: {market.get('evidence','')[:100]}")
                    else:reasons_by_pair.append('scope or creative eligibility check failed')
                else:reasons_by_pair.append('budget ranking or campaign cap assigned funds elsewhere')
            reason=max(set(reasons_by_pair),key=reasons_by_pair.count) if reasons_by_pair else 'Wilson-bound ranking rebalanced amounts across the same funded pairs'
            if reasons_by_pair and b-a and reason.startswith('budget ranking'):
                current_alt=next(((aid2,sid2) for aid2,sid2 in sorted(a-b) if sid2 in {sid for _,sid in b-a}),None)
                missing=next(iter(sorted(b-a)),None)
                if current_alt and missing:
                    ma=next((x for x in got['metric_rows'] if (x['ad_variant_id'],x['scope_id'])==missing),None)
                    mb=next((x for x in got['metric_rows'] if (x['ad_variant_id'],x['scope_id'])==current_alt),None)
                    if ma and mb and ma['cost_per_outcome_upper'] is not None and mb['cost_per_outcome_upper'] is not None:
                        reason=f"Wilson upper-CPO ranking selected {current_alt[0]} (${mb['cost_per_outcome']:.2f} point; ${mb['cost_per_outcome_upper']:.2f} upper) over sample pair {missing[0]} (${ma['cost_per_outcome']:.2f} point; ${ma['cost_per_outcome_upper']:.2f} upper)"
            reasons[reason]=reasons.get(reason,0)+1; differences.append(req['case_id'])
            if len(examples)<3:
                gm={f'{aid}/{sid}' for aid,sid in a}; rm={f'{aid}/{sid}' for aid,sid in b}
                amount_diffs=[{'ad_id':aid,'scope_id':sid,'sample_usd':sample_amounts.get((aid,sid),0),'current_usd':current_amounts.get((aid,sid),0)} for aid,sid in sorted(set(sample_amounts)|set(current_amounts)) if sample_amounts.get((aid,sid),0)!=current_amounts.get((aid,sid),0)]
                examples.append({'case_id':req['case_id'],'sample_only':sorted(rm-gm),'current_only':sorted(gm-rm),'amount_differences':amount_diffs,'reason':reason,'sample_unallocated_usd':float(ref['unallocated_budget_usd']),'current_unallocated_usd':float(got['unallocated'])})
    return {'cases':len(requests),'current_no_funding':current_no_funding,'sample_no_funding':reference_no_funding,'allocation_exact_amounts':exact,'allocation_exact_pairs':pair_exact,'allocation_different_cases':differences,'mean_allocation_jaccard':sum(overlap)/max(1,len(overlap)),'metric_matches':metric_match,'metric_comparisons':metric_total,'metric_match_rate':metric_match/max(1,metric_total),'generated_unallocated_share':generated_unallocated/max(1,total_budget),'sample_unallocated_share':reference_unallocated/max(1,total_budget),'difference_reasons':reasons,'three_difference_examples':examples}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('dataset'));a=p.parse_args();print(json.dumps(run(a.data),indent=2))
