from src.metrics import wilson,required_days
from src.tests_design import test_prices as estimate_test_prices
from src.retrieval import le

def test_wilson_contains_observed_rate():
    lo,hi=wilson(1,10); assert lo<=.1<=hi
def test_zero_denominator_is_unavailable_bound():
    assert wilson(0,0)==(None,None)
def test_cutoff_comparison_is_inclusive_date():
    assert le('2026-12-12','2026-12-12') and not le('2026-12-13','2026-12-12')
def test_metric_window_parse():
    assert required_days('seven_day_uninstall_rate')==7
def test_two_arm_media_and_setup_cost():
    assert estimate_test_prices('At least $27 of media per arm plus a one-time $6 setup fee.')==60
