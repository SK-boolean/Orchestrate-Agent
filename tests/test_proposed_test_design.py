from src.tests_design import asks_for_test,make_proposed_test,should_propose
from src.verifier import check
from src.main import _apply_text

def test_test_mode_is_not_a_test_request_but_followup_is():
    assert not asks_for_test('Credit the merchant first checkout in test mode.')
    assert asks_for_test('Propose one follow-up A/B test on the rollout-ready creative.')

def test_no_test_if_condition_is_not_met():
    req={'question':'Recommend a follow-up creative test for ad_28 only if the current cohort has a settled count of zero.'}
    metrics=[{'ad_variant_id':'ad_28','primary':{'status':'pending','value':None}}]
    assert should_propose(req,metrics,[],10)==(False,None)

def test_no_unrequested_test_without_plausible_allocation_change():
    req={'question':'Which ad should receive the remaining spend?'}
    funded={'ad_variant_id':'ad_1','scope':{'scope_id':'s1'}}
    metrics=[
      {'ad_variant_id':'ad_1','scope':{'scope_id':'s1'},'primary':{'name':'cost_per_outcome','status':'confirmed','value':5}},
      {'ad_variant_id':'ad_2','scope':{'scope_id':'s1'},'eligible_funding':False,'primary':{'name':'cost_per_outcome','status':'confirmed','value':4},'secondary':{'status':'confirmed','meets_limit':True}},
    ]
    assert should_propose(req,metrics,[funded],20)==(False,None)

def test_case93_test_is_concrete_and_cites_image_detail():
    req={'case_id':'case_93','question':'Keep the approved cue, audience, placement, offer, destination and CTA fixed. Propose one follow-up A/B test.',
         'objective':'cost_per_outcome','success_event':'verified_trade_in_estimate','secondary_metric':'late_gift_fulfillment_rate','secondary_operator':'<=','secondary_limit_pct':'8','budget_usd':'155','as_of':'2026-11-01','decision_deadline':'2026-11-10'}
    metric={'ad_variant_id':'ad_215','scope':{'scope_id':'scope_1108'},'primary':{'name':'cost_per_outcome','status':'confirmed','value':7.04}}
    obj=make_proposed_test(req,'',0,[metric],{'ad_id':'ad_215'},'scope_1108',{'kind':'visual','detail':'Two views of an iPhone show a raised rectangular camera module with three circular lenses, flash and a small sensor.','reference':'iphone-render.jpg','source_id':'vision:ad_215:0'})
    assert obj['arms']==['ad_215 current','ad_215 + triple-lens camera emphasis']
    assert obj['varied']==['triple-lens camera emphasis']
    assert set(('cue','audience','placement','offer','destination','CTA','measurement window'))<=set(obj['held_fixed'])
    assert 'current best $7.04' in obj['decision_rule'] and '8%' in obj['decision_rule']
    assert '10% improvement assumed' in obj['decision_rule']
    assert 'current best $7.04' in obj['decision_rule'] # best is scoped to the proposed test's market

def test_test_decision_rule_uses_the_case_primary_and_secondary_limits():
    req={'question':'Keep the audience fixed and run an A/B test.','objective':'net_value','success_event':'paid_fulfilled_unit',
      'secondary_metric':'return_rate','secondary_operator':'<=','secondary_limit_pct':'12','budget_usd':'50','as_of':'2026-01-01'}
    metrics=[{'ad_variant_id':'ad_1','scope':{'scope_id':'s1'},'primary':{'name':'net_value','value':30},'secondary':{'meets_limit':True}},
      {'ad_variant_id':'ad_1','scope':{'scope_id':'s2'},'primary':{'name':'net_value','value':99},'secondary':{'meets_limit':True}}]
    obj=make_proposed_test(req,'',0,metrics,{'ad_id':'ad_1','ad_copy':'Pay today, receive tomorrow.'},'s1')
    assert 'net value for paid fulfilled unit' in obj['decision_rule']
    assert 'current best $30.00' in obj['decision_rule'] and '<= 12%' in obj['decision_rule']
    assert '10% improvement assumed' in obj['decision_rule']
    assert obj['primary_rule']['switch_threshold']==33
    assert 'audience' in obj['held_fixed'] and 'measurement window' in obj['held_fixed']

def test_count_objective_rule_uses_its_numeric_switch_threshold():
    req={'question':'Run a creative test.','objective':'max_confirmed_outcomes','success_event':'qualified_signup',
      'secondary_metric':'refund_rate','secondary_operator':'<=','secondary_limit_pct':'4','budget_usd':'80','as_of':'2026-01-01'}
    metrics=[{'ad_variant_id':'ad_1','scope':{'scope_id':'s1'},'primary':{'name':'max_confirmed_outcomes','value':8},'secondary':{'meets_limit':True}}]
    obj=make_proposed_test(req,'',0,metrics,{'ad_id':'ad_1','ad_copy':'Sign up now.'},'s1')
    assert obj['primary_rule']['switch_threshold']==9
    assert 'reach at least 9 (current best 8; one additional outcome assumed)' in obj['decision_rule']
    assert '<= 4%' in obj['decision_rule']

def test_verifier_names_specific_proposed_test_subchecks():
    plan={'allocations':[],'unallocated':100,'metrics':[],'evidence':[],'extras':{'cards':[],'baselines':[1,2,3]},
          'comparisons':[{'status':'proposed','arms':['current one creative element','proposed one creative element'],'varied':['one creative element'],'held_fixed':['audience'],'decision_rule':'The old held fixed sentence.'}]}
    req={'budget_usd':100,'question':'Propose one follow-up test.','decision_deadline':None}
    errors=check(plan,req,[])
    assert 'proposed_test_arms_not_concrete_ad' in errors
    assert 'proposed_test_not_exactly_one_concrete_element' in errors
    assert 'proposed_test_missing_creative_evidence_citation' in errors
    assert 'proposed_test_primary_metric_or_numeric_switch_missing' in errors

def test_model_prose_cannot_mutate_a_proposed_test_object():
    proposed={'status':'proposed','arms':['ad_1 current','ad_1 + CTA emphasis'],'varied':['CTA emphasis'],
      'held_fixed':['audience','measurement window'],'decision_rule':'Switch if cost improves below $4 (current best $5) and returns <= 10%.',
      'available_for_test_usd':10,'estimated_cost_usd':None,'fits_budget':None,'fits_deadline':None}
    plan={'rationale':'Old rationale','creative':[],'comparisons':[dict(proposed)]}
    protected={k:plan['comparisons'][0][k] for k in proposed if k!='status'}
    assert _apply_text(plan,{'rationale':'New note.','comparison_text':['The audience liked the visual.']})
    assert {k:plan['comparisons'][0][k] for k in protected}==protected
    assert plan['comparisons'][0]['model_note']=='The audience liked the visual.'
