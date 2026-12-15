"""Outcome perturbation replay for robust/fragile allocation labels."""
from __future__ import annotations
import copy,math
from .allocator import allocate
from .metrics import wilson

DELTAS=(-.20,-.10,.10,.20)

def _perturb(option,delta,objective,unit,incentive):
    x=copy.deepcopy(option); clicks=int(x.get('clicks') or 0); old=int(x.get('outcomes') or 0)
    n=min(clicks,max(0,int(round(old*(1+delta))))) if clicks else int(round(old*(1+delta)))
    x['outcomes']=n; spend=float(x.get('spend_usd') or 0); lo,hi=wilson(n,clicks)
    x['cost_per_outcome']=spend/n if n else None
    x['cost_per_outcome_upper']=spend/(lo*clicks) if lo is not None and lo*clicks>0 and n>=5 else None
    if objective=='cost_per_outcome':
        x['primary']['value']=round(spend/n,4) if n else None
        x['primary']['bound']['upper']=round(x['cost_per_outcome_upper'],4) if x['cost_per_outcome_upper'] is not None else None
    elif objective=='net_value':
        contribution=unit-incentive if unit is not None else None
        x['primary']['value']=round(n*contribution-spend,4) if contribution is not None else None
        x['primary']['bound']['lower']=round((lo*clicks)*contribution-spend,4) if lo is not None and contribution is not None else None
    else:
        x['primary']['value']=n
        x['primary']['bound']['lower']=round((lo*clicks),4) if lo is not None else None
    active=x.get('active_limit'); scope_cap=x['scope'].get('max_spend_usd'); cap=float(scope_cap) if scope_cap is not None else math.inf
    if active and active.get('max_spend_usd') is not None:cap=min(cap,float(active['max_spend_usd']))
    if active and active.get('remaining_capacity') is not None and x['cost_per_outcome'] is not None:cap=min(cap,float(active['remaining_capacity'])*x['cost_per_outcome'])
    x['allocation_cap']=max(0,cap)
    return x

def run_sensitivity(options,budget,objective,base_allocations,unit=None,incentive=0):
    scenarios=[]
    for delta in DELTAS:
        perturbed=[_perturb(x,delta,objective,unit,incentive) for x in options]
        plan,left=allocate(perturbed,budget,objective)
        scenarios.append({'outcome_delta_pct':round(delta*100),'allocations':plan,'unallocated_budget_usd':left})
    base={(x['ad_variant_id'],x['scope']['scope_id']):float(x['allocation_usd']) for x in base_allocations}
    labels={}
    for key,amount in base.items():
        stable=True; deltas=[]
        for sc in scenarios:
            varied={(x['ad_variant_id'],x['scope']['scope_id']):float(x['allocation_usd']) for x in sc['allocations']}
            current=varied.get(key,0); deltas.append(current)
            if current<=0 or abs(current-amount)>max(1.0,amount*.20):stable=False
        labels[f'{key[0]}|{key[1]}']={'label':'robust' if stable else 'fragile','base_allocation_usd':amount,'perturbed_allocations_usd':deltas}
    return {'method':'re-optimize at -20%, -10%, +10%, +20% confirmed outcomes; missing scope caps remain unbounded within the request budget','scenarios':scenarios,'allocation_labels':labels}
