import json,os,urllib.error
from pathlib import Path
from unittest.mock import patch,Mock

from src.providers import validate_primary_key,ProviderConfigurationError
from src.llm import generate,ResumableProviderError
from src.media_tools import describe_image,extract_video_frames
from src.main import repository_root,output_path,_apply_text

def fake_reply(prompt,model='mock-model'):
    payload=json.loads(prompt.split('Evidence:\n',1)[1])
    response={'rationale':payload['rationale'],
      'creative_text':[{'proposed_change':x.get('proposed_change',''),'reason':x.get('reason','')} for x in payload.get('creative_recommendations',[])],
      'comparison_text':[x.get('finding',x.get('decision_rule','')) for x in payload.get('comparisons',[])]}
    return json.dumps(response),{'input_tokens':42,'output_tokens':15},model

def fake_call(provider,model,key,prompt):return fake_reply(prompt,model)

def test_gemini_missing_key_fails_clearly_without_reading_real_environment():
    with patch.dict(os.environ,{'LLM_PROVIDER':'gemini'},clear=True):
        try:validate_primary_key()
        except ProviderConfigurationError as exc:assert 'GEMINI_API_KEY is not set' in str(exc)
        else:raise AssertionError('missing primary key should fail')

def test_text_call_retries_caches_and_records_tokens(tmp_path):
    evidence={'rationale':'Fund $10.','creative_recommendations':[],'comparisons':[]}
    responses=iter([urllib.error.HTTPError('mock',429,'rate limited',None,None),None])
    def retry_then_success(provider,model,key,prompt):
        result=next(responses)
        if isinstance(result,Exception):raise result
        return fake_call(provider,model,key,prompt)
    with patch.dict(os.environ,{'LLM_PROVIDER':'gemini','LLM_MODEL':'mock-text','GEMINI_API_KEY':'mock-only'},clear=True),patch('src.llm.time.sleep') as sleep,patch('src.llm._call',side_effect=retry_then_success) as call:
        content,usage=generate(evidence,tmp_path,'run-test')
        assert content['rationale']=='Fund $10.'
        assert [r['status'] for r in usage['records']]==['http_error','success']
        assert usage['records'][-1]['input_tokens']==42 and usage['records'][-1]['output_tokens']==15
        assert sleep.call_count==1
        assert call.call_count==2
        cached,cached_usage=generate(evidence,tmp_path,'run-test')
        assert cached==content and cached_usage['cache_hit'] is True
        assert cached_usage['input_tokens']==cached_usage['output_tokens']==0

def test_provider_exhaustion_is_loud_and_resumable(tmp_path):
    evidence={'rationale':'No text mutation'}
    failure=urllib.error.HTTPError('mock',429,'rate limited',None,None)
    with patch.dict(os.environ,{'LLM_PROVIDER':'gemini','GEMINI_API_KEY':'mock-only'},clear=True),patch('src.llm.time.sleep'),patch('src.llm._call',side_effect=failure):
        try:generate(evidence,tmp_path,'run-fail')
        except ResumableProviderError as exc:
            assert 'Re-run the same command to resume' in str(exc)
            assert len(exc.records)==3 and all(x['status']=='http_error' for x in exc.records)
        else:raise AssertionError('provider exhaustion must stop the run')

def test_cache_only_miss_never_reads_provider_configuration_or_calls_model(tmp_path):
    evidence={'case_id':'case_cache_only','rationale':'Static baseline'}
    with patch.dict(os.environ,{},clear=True),patch('src.llm.provider_chain',side_effect=AssertionError('provider config was read')),patch('src.llm._call',side_effect=AssertionError('model called')):
        content,usage=generate(evidence,tmp_path,'run-cache-only',cache_only=True)
    assert content is None
    assert usage['records'][0]['status']=='cache_miss'

def test_provider_fallback_is_explicit_and_counted(tmp_path):
    evidence={'rationale':'Fund $5.','creative_recommendations':[],'comparisons':[]}
    unauthorized=urllib.error.HTTPError('mock',401,'unauthorized',None,None)
    def primary_then_fallback(provider,model,key,prompt):
        if provider=='gemini':raise unauthorized
        return fake_reply(prompt,model)
    with patch.dict(os.environ,{'LLM_PROVIDER':'gemini','LLM_MODEL':'mock-gemini','GEMINI_API_KEY':'mock-only','LLM_FALLBACKS':'openai:mock-openai','OPENAI_API_KEY':'mock-only'},clear=True),patch('src.llm._call',side_effect=primary_then_fallback):
        _,usage=generate(evidence,tmp_path,'run-fallback')
    assert usage['fallback'] is True
    assert [x['provider'] for x in usage['records']]==['gemini','openai']
    assert sum(bool(x['fallback']) for x in usage['records'])==1

def test_vision_call_uses_mock_tokens_cache_and_hard_cap(tmp_path):
    image=tmp_path/'creative.jpg';image.write_bytes(b'mock-image-bytes')
    state={'calls':0,'max_calls':1}
    with patch.dict(os.environ,{'LLM_PROVIDER':'gemini','GEMINI_API_KEY':'mock-only'},clear=True),patch('src.media_tools._vision_call',return_value=('Square image with readable headline Buy now.',{'input_tokens':8,'output_tokens':6},'mock-vision')) as call:
        description,usage=describe_image(image,'ad_1',1250,tmp_path/'cache',state,'run-vision')
        assert description and usage['input_tokens']==8 and usage['output_tokens']==6
        assert state['calls']==1 and usage['records'][0]['status']=='success'
        again,hit=describe_image(image,'ad_1',1250,tmp_path/'cache',state,'run-vision')
        assert again==description and hit['cache_hit'] is True and hit['input_tokens']==0
        other,limited=describe_image(image,'ad_1',2500,tmp_path/'cache',state,'run-vision')
        assert other is None and limited['records'][0]['status']=='cap_reached'
        assert call.call_count==1

def test_frame_extraction_preserves_original_timestamps(tmp_path):
    video=tmp_path/'original.mp4';video.write_bytes(b'mock-video')
    seen=[]
    def fake_ffmpeg(command,**kwargs):
        seen.append(command[command.index('-ss')+1]);Path(command[-1]).write_bytes(b'frame')
    with patch('src.media_tools.subprocess.run',side_effect=fake_ffmpeg):
        frames=extract_video_frames(video,1140,3710,tmp_path/'frames',3)
    assert [x['timestamp_ms'] for x in frames]==[1140,2425,3710]
    assert seen==['1.140','2.425','3.710']

def test_model_text_cannot_change_allocation_fields():
    plan={'rationale':'old','creative':[],'comparisons':[],'allocations':[{'ad_variant_id':'ad_1','allocation_usd':8}],'unallocated':2}
    before=json.dumps(plan['allocations'],separators=(',',':')),plan['unallocated']
    assert _apply_text(plan,{'rationale':'reworded','allocations':[{'allocation_usd':999}]})
    assert (json.dumps(plan['allocations'],separators=(',',':')),plan['unallocated'])==before

def test_output_path_is_repo_root_not_cwd():
    root=repository_root()
    with patch('pathlib.Path.cwd',return_value=root.parent):
        assert output_path()==root/'output.csv'
