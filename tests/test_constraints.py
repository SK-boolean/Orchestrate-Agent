from src.allocator import allocate
from src.verifier import check

def test_allocator_respects_budget_and_aggregate_scope_cap():
    s={'scope_id':'scope_a','eligible':1,'max_spend_usd':50}
    opts=[{'ad_variant_id':'ad_1','scope_id':'scope_a','scope':s,'allocation_cap':40,'cost_per_outcome_upper':1,'outcomes':10}, {'ad_variant_id':'ad_2','scope_id':'scope_a','scope':s,'allocation_cap':40,'cost_per_outcome_upper':2,'outcomes':8}]
    allocations,left=allocate(opts,100,'cost_per_outcome')
    assert sum(x['allocation_usd'] for x in allocations)==50 and left==50

def test_missing_scope_cap_is_unbounded_within_request_budget():
    s={'scope_id':'scope_uncapped','eligible':1,'max_spend_usd':None}
    opts=[{'ad_variant_id':'ad_1','scope_id':'scope_uncapped','scope':s,'allocation_cap':75,'cost_per_outcome':2}]
    allocations,left=allocate(opts,100,'cost_per_outcome')
    assert sum(x['allocation_usd'] for x in allocations)==75 and left==25

def test_zero_cap_and_ineligible_scopes_are_never_funded():
    options=[
        {'ad_variant_id':'ad_zero','scope_id':'s0','scope':{'scope_id':'s0','eligible':1,'max_spend_usd':0},'allocation_cap':100,'cost_per_outcome':1},
        {'ad_variant_id':'ad_bad','scope_id':'s1','scope':{'scope_id':'s1','eligible':0,'max_spend_usd':None},'allocation_cap':100,'cost_per_outcome':1},
        {'ad_variant_id':'ad_null','scope_id':'s2','scope':{'scope_id':'s2','eligible':1,'max_spend_usd':None},'allocation_cap':10,'cost_per_outcome':1},
    ]
    allocations,left=allocate(options,100,'cost_per_outcome')
    assert [(x['ad_variant_id'],x['scope']['scope_id']) for x in allocations]==[('ad_null','s2')]
    assert left==90

def test_verifier_accepts_uncapped_scope():
    plan={'allocations':[{'ad_variant_id':'ad_1','scope':{'scope_id':'scope_uncapped'},'allocation_usd':75}],'unallocated':25,'metrics':[{'ad_variant_id':'ad_1','scope':{'scope_id':'scope_uncapped'},'allocation_cap_usd':100,'secondary':{'meets_limit':True,'value':1,'operator':'<=','limit':2}}],'evidence':[],'extras':{'cards':[{'evidence':['source']}],'consistency_checks':[{'ad_id':'ad_1','scope_id':'scope_uncapped'}],'risk_tiers':[{'ad_variant_id':'ad_1','scope_id':'scope_uncapped'}],'baselines':[1,2,3]}}
    errors=check(plan,{'budget_usd':100},[{'scope_id':'scope_uncapped','eligible':1,'max_spend_usd':None}])
    assert 'scope_cap' not in errors and 'aggregate_scope_cap' not in errors
def test_verifier_catches_ineligible_scope_and_bad_arithmetic():
    plan={'allocations':[{'ad_variant_id':'ad_1','scope':{'scope_id':'scope_a'},'allocation_usd':80}],'unallocated':10,'metrics':[{'ad_variant_id':'ad_1','scope':{'scope_id':'scope_a'},'allocation_cap_usd':100,'secondary':{'meets_limit':True,'value':1,'operator':'<=','limit':2}}],'evidence':[],'extras':{'cards':[]}}
    errors=check(plan,{'budget_usd':100},[{'scope_id':'scope_a','eligible':0,'max_spend_usd':100}])
    assert 'ineligible_scope' in errors and 'budget_arithmetic' in errors
