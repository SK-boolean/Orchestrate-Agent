"""Greedy, constraint-first budget allocation."""
from __future__ import annotations
import math
from functools import cmp_to_key

def rank_options(options,objective):
    def compare(a,b):
        av=a.get('cost_per_outcome'); bv=b.get('cost_per_outcome')
        av=float(av) if av is not None else math.inf
        bv=float(bv) if bv is not None else math.inf
        if av!=bv:return -1 if av<bv else 1
        ka=(a['ad_variant_id'],a['scope_id']); kb=(b['ad_variant_id'],b['scope_id'])
        return -1 if ka<kb else (1 if ka>kb else 0)
    return sorted(options,key=cmp_to_key(compare))

def allocate(options,budget,objective):
    options=[x for x in options if x.get('scope',{}).get('eligible')==1 and (x.get('scope',{}).get('max_spend_usd') is None or float(x['scope']['max_spend_usd'])>0)]
    result=[]; remaining=float(budget)
    scope_left={}
    for x in options:
        sid=x['scope_id']
        if sid not in scope_left:
            cap=x['scope'].get('max_spend_usd')
            scope_left[sid]=float(cap) if cap is not None else remaining
    for x in rank_options(options,objective):
        if remaining<=0:break
        amount=math.floor(min(remaining,scope_left.get(x['scope_id'],0),float(x.get('allocation_cap',0)))+1e-9)
        if amount>0:
            result.append({'ad_variant_id':x['ad_variant_id'],'scope':{'scope_id':x['scope_id']},'allocation_usd':amount,'robust':bool(x.get('robust'))})
            x['allocated_usd']=amount; remaining-=amount; scope_left[x['scope_id']]-=amount
    return result,round(float(budget)-sum(a['allocation_usd'] for a in result),2)
