from __future__ import annotations
import argparse,csv,json,os,sys,uuid,shutil
from datetime import datetime,timezone
from pathlib import Path
from collections import Counter
from .retrieval import Retriever
from .planner import plan_case
from .verifier import check,verify_quoted_numbers
from .render import write_csv,validate_csv
from .llm import generate,ResumableProviderError
from .providers import validate_primary_key,provider_chain
from .pricing import load_pricing,estimate_cost,require_model_entries,PricingConfigurationError

def repository_root()->Path:return Path(__file__).resolve().parents[2]
def output_path()->Path:return repository_root()/'output.csv'

def _text_items(content):
    if not isinstance(content,dict):return []
    out=[content.get('rationale','')]
    for x in content.get('creative_text',[]) if isinstance(content.get('creative_text',[]),list) else []:
        if isinstance(x,dict):out.extend([x.get('proposed_change',''),x.get('reason','')])
    out.extend(content.get('comparison_text',[]) if isinstance(content.get('comparison_text',[]),list) else [])
    return [str(x) for x in out if x]

def _apply_text(plan,content):
    if not isinstance(content,dict) or not content.get('rationale'):return False
    ctext=content.get('creative_text',[]);ttext=content.get('comparison_text',[])
    if ctext and (not isinstance(ctext,list) or len(ctext)!=len(plan['creative'])):return False
    if ttext and (not isinstance(ttext,list) or len(ttext)!=len(plan['comparisons'])):return False
    if any(not isinstance(x,dict) for x in ctext) or any(not isinstance(x,str) for x in ttext):return False
    plan['rationale']=str(content['rationale']).replace('\r',' ').replace('\n',' ').strip()
    for item,src in zip(plan['creative'],ctext):
        if item.get('element') in ('budget decision','original creative visual'):
            continue
        if src.get('proposed_change'):item['proposed_change']=str(src['proposed_change']).replace('\n',' ').strip()
        if src.get('reason'):item['reason']=str(src['reason']).replace('\n',' ').strip()
    for item,text in zip(plan['comparisons'],ttext):
        if text:
            clean=text.replace('\n',' ').strip()
            # Proposed-test fields are deterministic evidence-backed structure.
            # The model may contribute surrounding prose only, never rewrite it.
            if item.get('status')=='proposed':item['model_note']=clean
            else:item['finding' if 'finding' in item else 'decision_rule']=clean
    return True

def _text_response_issue(plan,content):
    if not isinstance(content,dict) or not content.get('rationale'):return 'missing_rationale'
    ctext=content.get('creative_text',[]);ttext=content.get('comparison_text',[])
    if ctext and (not isinstance(ctext,list) or len(ctext)!=len(plan['creative'])):return 'creative_array_length_mismatch'
    if ttext and (not isinstance(ttext,list) or len(ttext)!=len(plan['comparisons'])):return 'comparison_array_length_mismatch'
    if any(not isinstance(x,dict) for x in ctext):return 'creative_item_not_object'
    if any(not isinstance(x,str) for x in ttext):return 'comparison_item_not_string'
    return None

def _append_records(path,records,run_id):
    if not records:return
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a',encoding='utf-8',newline='\n') as f:
        for record in records:
            item=dict(record);item['run_id']=run_id
            f.write(json.dumps(item,ensure_ascii=False,separators=(',',':'))+'\n')

def _read_records(path,run_id):
    if not path.exists():return []
    out=[]
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line.strip():continue
        item=json.loads(line)
        if item.get('run_id')==run_id:out.append(item)
    return out

def _usage_report(path,req_count,records,run_id):
    calls=[x for x in records if x.get('status') in ('success','http_error','error')]
    verification_rejected=[x for x in records if x.get('status')=='verification_rejected']
    successes=[x for x in calls if x.get('status')=='success']
    cache_hits=[x for x in records if x.get('status')=='cache_hit']
    fallback_records=[x for x in records if x.get('fallback')]
    token_in=sum(int(x.get('input_tokens') or 0) for x in calls);token_out=sum(int(x.get('output_tokens') or 0) for x in calls)
    pricing=load_pricing(Path(__file__).resolve().parents[1]/'pricing.json')
    cost,model_costs,unpriced=estimate_cost(records,pricing)
    models=sorted({f"{x.get('provider')}/{x.get('model')}" for x in calls if x.get('model')})
    by=Counter((x.get('kind'),x.get('provider'),x.get('model'),x.get('status')) for x in records)
    lines=['# Usage report','',f'- Run ID: {run_id}',f'- Requests: {req_count}',f'- Provider calls/attempts: {len(calls)} ({len(successes)} successful; {len(calls)-len(successes)} failed attempts)',f'- Verification-rejected responses: {len(verification_rejected)} (the underlying provider attempt is counted when it occurred in this run; cache-only rejection does not imply a new call)',f'- Cache hits: {len(cache_hits)}',f'- Cache misses: {sum(x.get("status")=="cache_miss" for x in records)}',f'- Fallback attempts/calls: {len(fallback_records)}',f'- Fallback cases: {len({x.get("case_id") for x in fallback_records if x.get("case_id")})}',f'- Models used: {", ".join(models) if models else "none"}',f'- Input tokens from successful provider calls: {token_in}',f'- Output tokens from successful provider calls: {token_out}',f'- Total tokens: {token_in+token_out}',f'- Average tokens per request: {(token_in+token_out)/max(1,req_count):.2f}',f'- Estimated total cost: ${cost:.6f}' if cost is not None else f'- Estimated total cost: unavailable; populate pricing.json rates for {unpriced or "used models"}.',f'- Estimated cost per request: ${cost/max(1,req_count):.8f}' if cost is not None else '- Estimated cost per request: unavailable until all used model prices are filled.', '', '## Prices used']
    for name in sorted(model_costs):
        item=model_costs[name]
        entry=pricing['models'][name]
        rates=f"input ${item['input_price']}/million, output ${item['output_price']}/million" if item['input_price'] is not None and item['output_price'] is not None else 'input/output price not configured'
        value=f"${item['cost']:.6f}" if item['input_price'] is not None and item['output_price'] is not None else 'unavailable'
        lines.append(f"- {name}: {rates}; {item['attempts']} attempts, {item['input_tokens']} input and {item['output_tokens']} output tokens; estimated cost {value}. Source: {entry.get('source_note','unspecified')}; date: {entry.get('source_date') or 'not set'}.")
    if not model_costs: lines.append('- No provider model was called in this run.')
    lines += ['', '## Per-call records']
    for (kind,provider,model,status),n in sorted(by.items(),key=lambda x:str(x[0])):
        subset=[x for x in records if (x.get('kind'),x.get('provider'),x.get('model'),x.get('status'))==(kind,provider,model,status)]
        ti=sum(int(x.get('input_tokens') or 0) for x in subset);to=sum(int(x.get('output_tokens') or 0) for x in subset)
        lines.append(f'- {kind}: {provider}/{model or "n/a"}, status {status}: {n} records; {ti} input and {to} output tokens.')
    lines += ['', 'Failed provider attempts stop the run after retry/fallback policy is exhausted. Re-running the same command resumes the incomplete run from successful per-case caches. Deterministic wording is used only with explicit --no-llm, or after a visible verifier-rejection record.']
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')

def _run_state(evaldir,force_new=False):
    state_path=evaldir/'run_state.json';state={}
    if state_path.exists():
        try:state=json.loads(state_path.read_text(encoding='utf-8'))
        except (ValueError,OSError):state={}
    if not force_new and state.get('status') in ('running','failed') and state.get('run_id'):
        state['status']='running';return state_path,state,True
    state={'run_id':uuid.uuid4().hex,'status':'running','started_at':datetime.now(timezone.utc).isoformat()}
    return state_path,state,False

def _archive_caches(evaldir:Path)->Path|None:
    archive_root=evaldir/'cache_archive'/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    moved=False
    for cache_name in ('llm_cache','vision_cache'):
        cache_path=evaldir/cache_name
        if cache_path.exists():
            archive_root.mkdir(parents=True,exist_ok=True);shutil.move(str(cache_path),str(archive_root/cache_name));moved=True
    return archive_root if moved else None

def _vision_cap(repo_root:Path)->int:
    config_path=repo_root/'code'/'config.json'
    try: configured=int(json.loads(config_path.read_text(encoding='utf-8')).get('vision_max_calls',100))
    except (OSError,ValueError,TypeError) as exc: raise RuntimeError(f'Invalid vision cap config {config_path}: {exc}') from exc
    value=int(os.environ['VISION_MAX_CALLS']) if 'VISION_MAX_CALLS' in os.environ else configured
    if value<0:raise RuntimeError('VISION_MAX_CALLS must be zero or a positive integer')
    return value

def _active_runtime(cache_only:bool,no_llm:bool,repo_root:Path)->dict:
    mode='cache-only' if cache_only else ('deterministic/no-LLM' if no_llm else 'real-provider')
    if cache_only: models=['cached model metadata']
    elif no_llm: models=[]
    else:
        try:models=[f'{provider}/{model}' for provider,model in provider_chain()]
        except Exception:models=['provider configuration required']
    cap=0 if cache_only or no_llm else _vision_cap(repo_root)
    return {'mode':mode,'models':models,'vision_cap':cap}

def run_job(data_dir:Path|None=None,repo_root:Path|None=None,artifact_root:Path|None=None,no_llm:bool=False,build_package:bool=True,cache_only:bool=False,fresh:bool=False):
    repo_root=(repo_root or repository_root()).resolve();data_dir=(data_dir or repo_root/'dataset').resolve()
    run_root=(artifact_root or repo_root).resolve();code_state=run_root/'code';evaldir=code_state/'evaluation';trace_dir=code_state/'traces'
    evaldir.mkdir(parents=True,exist_ok=True);trace_dir.mkdir(parents=True,exist_ok=True)
    if fresh:
        _archive_caches(evaldir)
    if not no_llm and not cache_only:
        require_model_entries(provider_chain(),load_pricing(repo_root/'code'/'pricing.json'))
        validate_primary_key()
    previous_state_path=evaldir/'run_state.json';previous_state={}
    if cache_only and previous_state_path.exists():
        try:previous_state=json.loads(previous_state_path.read_text(encoding='utf-8'))
        except (ValueError,OSError):previous_state={}
    source_run_id=previous_state.get('run_id')
    if cache_only:
        vision_roots=evaldir/'vision_cache'
        populated=[p for p in vision_roots.iterdir() if p.is_dir() and any((p/'vision').glob('*.json'))] if vision_roots.exists() else []
        if source_run_id and not any(p.name==source_run_id for p in populated):
            source_run_id=max(populated,key=lambda p:p.stat().st_mtime).name if populated else source_run_id
    state_path,state,resuming=_run_state(evaldir,force_new=fresh);run_id=state['run_id'];state_path.write_text(json.dumps(state),encoding='utf-8')
    usage_path=evaldir/'usage.jsonl';vision_path=evaldir/'vision_usage.jsonl'
    if not resuming:
        usage_path.write_text('',encoding='utf-8');vision_path.write_text('',encoding='utf-8')
    text_cache=evaldir/'llm_cache'/run_id;media_cache=(evaldir/'vision_cache'/source_run_id if cache_only and source_run_id else evaldir/'vision_cache'/run_id)
    cache_sources=[x for x in (evaldir/'llm_cache').iterdir() if x.is_dir()] if (evaldir/'llm_cache').exists() else []
    with (data_dir/'marketing_requests.csv').open(encoding='utf-8-sig',newline='') as f:reqs=list(csv.DictReader(f))
    max_vision=0 if cache_only or no_llm else _vision_cap(repo_root);vision_state={'calls':0,'max_calls':max_vision};results=[];zero_repairs=0;invariant_diffs=0;cache_misses=[];cache_rejections=[]
    try:
        for req in reqs:
            ret=Retriever(data_dir,trace_dir/(req['case_id']+'.json'));ret.vision_state=vision_state;ret.media_cache=media_cache;ret.current_case_id=req['case_id'];ret.usage_sink=lambda items:_append_records(vision_path,items,run_id)
            ret.media_enabled=not no_llm
            ret.cache_only=cache_only
            req=ret.get_request(req['case_id']) or req;plan=plan_case(req,ret)
            trace=json.loads((trace_dir/(req['case_id']+'.json')).read_text(encoding='utf-8'))
            problems=check(plan,req,list(plan['scope_map'].values()),trace,{'segments':{x['segment_report_id']:x for x in ret.tables['video_segment_metrics']}})
            if not problems:zero_repairs+=1
            plan['extras']['verifier_violations']=problems;plan['extras']['zero_repair']=not problems
            if no_llm:
                _append_records(usage_path,[{'kind':'text','provider':'deterministic','model':None,'status':'deterministic_requested','cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':False,'case_id':req['case_id']}],run_id)
            else:
                pack={'case_id':req['case_id'],'objective':req['objective'],'allocations':plan['allocations'],'unallocated':plan['unallocated'],'metrics':plan['metrics'],'rationale':plan['rationale'],'creative_recommendations':plan['creative'],'comparisons':plan['comparisons'],'citations':plan['evidence'][:30]}
                before_alloc=json.dumps(plan['allocations'],ensure_ascii=False,separators=(',',':'));before_unalloc=plan['unallocated']
                try:content,usage=generate(pack,text_cache,run_id,cache_only=cache_only,cache_sources=cache_sources)
                except ResumableProviderError as exc:
                    for record in exc.records:record['case_id']=req['case_id']
                    _append_records(vision_path if exc.records and exc.records[0].get('kind')=='vision' else usage_path,exc.records,run_id);raise
                for record in usage.get('records',[]):record['case_id']=req['case_id']
                _append_records(usage_path,usage.get('records',[]),run_id)
                if content is None:
                    cache_misses.append(req['case_id'])
                    plan['extras']['llm_cache_status']='miss_needs_real_model_call'
                    content={}
                number_check=verify_quoted_numbers('\n'.join(_text_items(content)),pack)
                response_issue=_text_response_issue(plan,content)
                response_valid=bool(content) and number_check['passed'] and response_issue is None and _apply_text(plan,content)
                if not response_valid and content and usage.get('cache_hit') and not cache_only:
                    cache_rejections.append(req['case_id'])
                    try:content,usage=generate(pack,text_cache,run_id,cache_only=False,cache_sources=cache_sources,force_refresh=True)
                    except ResumableProviderError as exc:
                        for record in exc.records:record['case_id']=req['case_id']
                        _append_records(usage_path,exc.records,run_id);raise
                    for record in usage.get('records',[]):record['case_id']=req['case_id']
                    _append_records(usage_path,usage.get('records',[]),run_id)
                    number_check=verify_quoted_numbers('\n'.join(_text_items(content)),pack)
                    response_issue=_text_response_issue(plan,content)
                    response_valid=bool(content) and number_check['passed'] and response_issue is None and _apply_text(plan,content)
                if response_valid:
                    plan['extras']['llm_number_verification']=number_check
                    if usage.get('cache_hit'):plan['extras']['llm_cache_status']='hit_verified'
                else:
                    if content:
                        rejected_cached=bool(usage.get('cache_hit'))
                        if rejected_cached and req['case_id'] not in cache_rejections:cache_rejections.append(req['case_id'])
                        reject_reason=(response_issue if response_issue else ('numeric_verifier_rejected: '+','.join(number_check.get('unverified_numbers',[])) if not number_check.get('passed') else 'response_shape_rejected'))
                        record={'kind':'text','provider':usage.get('provider'),'model':usage.get('model'),'status':'verification_rejected','cache_hit':rejected_cached,'input_tokens':0,'output_tokens':0,'fallback':False,'fallback_reason':reject_reason,'case_id':req['case_id'],'run_id':run_id}
                        _append_records(usage_path,[record],run_id)
                        if rejected_cached:
                            plan['extras']['llm_cache_status']='hit_rejected_needs_regeneration'
                            plan['extras']['llm_cache_rejection_reason']=reject_reason
                    plan['extras']['llm_number_verification']=number_check
                    if content:plan['extras']['llm_fallback_reason']='cached response shape or numeric verifier rejected generated wording'
                after_alloc=json.dumps(plan['allocations'],ensure_ascii=False,separators=(',',':'));after_unalloc=plan['unallocated']
                if before_alloc!=after_alloc or before_unalloc!=after_unalloc:
                    invariant_diffs+=1;raise RuntimeError(f"Model changed allocations_json or unallocated_budget_usd for {req['case_id']}")
            results.append(plan)
    except ResumableProviderError:
        state['status']='failed';state_path.write_text(json.dumps(state),encoding='utf-8')
        records=_read_records(usage_path,run_id)+_read_records(vision_path,run_id);_usage_report(evaldir/'usage_report.md',len(reqs),records,run_id)
        raise
    except Exception:
        state['status']='failed';state_path.write_text(json.dumps(state),encoding='utf-8')
        records=_read_records(usage_path,run_id)+_read_records(vision_path,run_id);_usage_report(evaldir/'usage_report.md',len(reqs),records,run_id)
        raise
    output_file=run_root/'output.csv';write_csv(results,output_file);csv_check=validate_csv(output_file,[x['case_id'] for x in reqs])
    (evaldir/'plan_extras.jsonl').write_text(''.join(json.dumps(x['extras'],ensure_ascii=False)+'\n' for x in results),encoding='utf-8')
    records=_read_records(usage_path,run_id)+_read_records(vision_path,run_id);_usage_report(evaldir/'usage_report.md',len(reqs),records,run_id)
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]));from evaluation.evaluator import run as evaluate
    counts,faults=evaluate(run_root,data_dir)
    archive=None
    if build_package:
        from package_submission import build
        archive=build(repo_root)
    state['status']='complete';state['completed_at']=datetime.now(timezone.utc).isoformat();state_path.write_text(json.dumps(state),encoding='utf-8')
    model_names=sorted({f"{x.get('provider')}/{x.get('model')}" for x in records if x.get('status')=='success' and x.get('model')})
    fallback_count=sum(bool(x.get('fallback')) for x in records)
    token_counts={'input':sum(int(x.get('input_tokens') or 0) for x in records),'output':sum(int(x.get('output_tokens') or 0) for x in records)}
    return {'cases':len(results),'csv':csv_check,'zero_repair':zero_repairs,'evaluation':dict(counts),'faults_caught':sum(x['caught'] for x in faults.values()),'faults_total':len(faults),'vision_calls':vision_state['calls'],'models':model_names,'fallback_count':fallback_count,'tokens':token_counts,'allocation_invariant_differences':invariant_diffs,'cache_only':cache_only,'cache_misses':cache_misses,'cache_rejections':cache_rejections,'new_text_calls_required':len(set(cache_misses)|set(cache_rejections)),'archive':str(archive) if archive else None,'output':str(output_file),'run_id':run_id,'resumed':resuming,'vision_cap':max_vision}

def main(argv=None):
    parser=argparse.ArgumentParser();parser.add_argument('--data',type=Path,default=None);parser.add_argument('--no-llm',action='store_true');parser.add_argument('--cache-only',action='store_true',help='Never call model providers; reuse exact cached responses only and report cache misses.');parser.add_argument('--fresh',action='store_true',help='Archive existing text and vision caches and start a new run id.');args=parser.parse_args(argv)
    root=repository_root();data=(root/args.data).resolve() if args.data and not args.data.is_absolute() else (args.data.resolve() if args.data else root/'dataset')
    runtime=_active_runtime(args.cache_only,args.no_llm,root)
    print(f"Active mode: {runtime['mode']}; model(s): {', '.join(runtime['models']) if runtime['models'] else 'none'}; vision cap: {runtime['vision_cap']}; fresh: {args.fresh}")
    try:summary=run_job(data,root,no_llm=args.no_llm,cache_only=args.cache_only,fresh=args.fresh)
    except ResumableProviderError as exc:
        print(str(exc),file=sys.stderr);raise SystemExit(2)
    except Exception as exc:
        from .providers import ProviderConfigurationError
        if isinstance(exc,(ProviderConfigurationError,PricingConfigurationError)):print(str(exc),file=sys.stderr);raise SystemExit(2)
        raise
    print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':main()
