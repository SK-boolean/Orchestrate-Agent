from evaluation.sample_agreement import allocation_jaccard

def test_two_empty_allocation_sets_have_full_jaccard_agreement():
    assert allocation_jaccard(set(),set())==1.0

def test_disjoint_nonempty_allocation_sets_have_zero_jaccard():
    assert allocation_jaccard({'a'},{'b'})==0.0
