from src.planner import _scope_match

def test_nashik_copy_passes_only_in_nashik_scope():
    ad={'ad_id':'ad_71','ad_copy':'In Panchvati, Nashik? Visit the Amul Scooping Parlour and pick a flavour at the counter.','cta':'Learn more'}
    nashik={'scope_id':'scope_63','region':'Nashik','country':'IN','language':'en-IN'}
    parbhani={'scope_id':'scope_13','region':'Parbhani','country':'IN','language':'en-IN'}
    parbhani_eligible={'scope_id':'scope_114','region':'Parbhani','country':'IN','language':'en-IN'}
    known=[nashik,parbhani,parbhani_eligible]
    checks={(x['scope_id'],x['result']) for x in _scope_match(ad,nashik,known) if x['check']=='creative_market_matches_scope'}
    checks|={(x['scope_id'],x['result']) for x in _scope_match(ad,parbhani,known) if x['check']=='creative_market_matches_scope'}
    checks|={(x['scope_id'],x['result']) for x in _scope_match(ad,parbhani_eligible,known) if x['check']=='creative_market_matches_scope'}
    assert ('scope_63','pass') in checks
    assert ('scope_13','fail') in checks
    assert ('scope_114','fail') in checks

def test_copy_without_a_place_is_not_unclear():
    ad={'ad_id':'ad_generic','ad_copy':'Order now and get delivery with every purchase.','cta':'Shop now'}
    scope={'scope_id':'scope_a','region':'Nashik','country':'IN','language':'en-IN'}
    checks=_scope_match(ad,scope,[scope])
    assert next(x for x in checks if x['check']=='creative_market_matches_scope')['result']=='pass'

def test_market_name_with_following_capitalized_copy_is_not_unknown_place():
    ad={'ad_id':'ad_74','ad_copy':'A feast for all ice cream lovers at Panchvati, Nashik Scoop up your joys.','cta':'Learn more'}
    scope={'scope_id':'scope_parbhani','region':'Parbhani','country':'IN','language':'en-IN'}
    all_scopes=[scope,{'scope_id':'scope_nashik','region':'Nashik','country':'IN','language':'en-IN'}]
    checks=_scope_match(ad,scope,all_scopes)
    assert next(x for x in checks if x['check']=='creative_market_matches_scope')['result']=='fail'
    assert next(x for x in checks if x['check']=='cta_audience_placement_fit')['result']=='pass'
