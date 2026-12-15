import json
from pathlib import Path
from unittest.mock import patch

import pytest

from src.main import _vision_cap, _usage_report, _active_runtime, _archive_caches, _run_state
from src.pricing import PricingConfigurationError, estimate_cost, require_model_entries

def test_vision_cap_uses_config_default_and_environment_override(tmp_path):
    (tmp_path/'code').mkdir()
    (tmp_path/'code'/'config.json').write_text('{"vision_max_calls":100}',encoding='utf-8')
    with patch.dict('os.environ',{},clear=True):
        assert _vision_cap(tmp_path)==100
    with patch.dict('os.environ',{'VISION_MAX_CALLS':'59'},clear=True):
        assert _vision_cap(tmp_path)==59

def test_default_runtime_is_real_with_full_configured_cap(tmp_path):
    (tmp_path/'code').mkdir()
    (tmp_path/'code'/'config.json').write_text('{"vision_max_calls":100}',encoding='utf-8')
    with patch.dict('os.environ',{'LLM_PROVIDER':'gemini','LLM_MODEL':'mock-flash'},clear=True):
        runtime=_active_runtime(False,False,tmp_path)
    assert runtime=={'mode':'real-provider','models':['gemini/mock-flash'],'vision_cap':100}
    assert _active_runtime(True,False,tmp_path)['mode']=='cache-only'
    assert _active_runtime(True,False,tmp_path)['vision_cap']==0

def test_fresh_archives_text_and_vision_cache_and_starts_new_run(tmp_path):
    ev=tmp_path/'code'/'evaluation'
    for name in ('llm_cache','vision_cache'):
        folder=ev/name/'prior-run';folder.mkdir(parents=True)
        (folder/'marker').write_text(name,encoding='utf-8')
    state_path=ev/'run_state.json';state_path.parent.mkdir(parents=True,exist_ok=True)
    state_path.write_text('{"run_id":"old-run","status":"failed"}',encoding='utf-8')
    archive=_archive_caches(ev)
    assert archive is not None
    assert not (ev/'llm_cache').exists() and not (ev/'vision_cache').exists()
    assert (archive/'llm_cache'/'prior-run'/'marker').read_text(encoding='utf-8')=='llm_cache'
    assert (archive/'vision_cache'/'prior-run'/'marker').read_text(encoding='utf-8')=='vision_cache'
    _,state,resuming=_run_state(ev,force_new=True)
    assert state['run_id']!='old-run' and not resuming

def test_pricing_calculates_cost_per_million_tokens():
    records=[{'status':'success','provider':'gemini','model':'flash','input_tokens':1_000_000,'output_tokens':500_000}]
    pricing={'models':{'gemini/flash':{'input_usd_per_million_tokens':2,'output_usd_per_million_tokens':4}}}
    cost,models,unpriced=estimate_cost(records,pricing)
    assert cost==4 and unpriced is None
    assert models['gemini/flash']['cost']==4

def test_used_model_without_pricing_entry_fails_clearly():
    with pytest.raises(PricingConfigurationError,match='Missing pricing.json model entries.*gemini/unknown'):
        estimate_cost([{'status':'success','provider':'gemini','model':'unknown'}],{'models':{}})

def test_configured_real_model_without_price_fails_before_call():
    with pytest.raises(PricingConfigurationError,match='configured model.*gemini/unlisted'):
        require_model_entries([('gemini','unlisted')],{'models':{}})

def test_usage_report_lists_estimated_cost_prices_and_request_cost(tmp_path):
    pricing_path=Path(__file__).resolve().parents[1]/'pricing.json'
    prior=pricing_path.read_text(encoding='utf-8')
    test_config={'currency':'USD','models':{'mock/flash':{'input_usd_per_million_tokens':1,'output_usd_per_million_tokens':2,'source_note':'unit test source','source_date':'2026-12-13'}}}
    try:
        pricing_path.write_text(json.dumps(test_config),encoding='utf-8')
        report=tmp_path/'usage.md'
        _usage_report(report,2,[{'status':'success','provider':'mock','model':'flash','input_tokens':1000000,'output_tokens':500000}], 'test-run')
        text=report.read_text(encoding='utf-8')
        assert 'Estimated total cost: $2.000000' in text
        assert 'Estimated cost per request: $1.00000000' in text
        assert 'unit test source' in text and '2026-12-13' in text
    finally:
        pricing_path.write_text(prior,encoding='utf-8')
