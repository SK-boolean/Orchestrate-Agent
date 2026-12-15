"""Cached text generation with retries, provider fallback, and resumable errors."""
from __future__ import annotations
import hashlib,json,random,time,urllib.error,urllib.request
from pathlib import Path
from .providers import api_key,provider_chain,ProviderConfigurationError

class ResumableProviderError(RuntimeError):
    def __init__(self,message:str,records:list[dict]):
        super().__init__(message);self.records=records

def _call(provider,model,key,prompt):
    if provider=='openai':
        body={'model':model,'messages':[{'role':'user','content':prompt}],'temperature':0}
        req=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=40) as resp:data=json.loads(resp.read())
        usage=data.get('usage',{});text=data['choices'][0]['message']['content'];u={'input_tokens':usage.get('prompt_tokens',0),'output_tokens':usage.get('completion_tokens',0)}
    else:
        body={'contents':[{'parts':[{'text':prompt}]}],'generationConfig':{'temperature':0}}
        url=f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}'
        req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=40) as resp:data=json.loads(resp.read())
        usage=data.get('usageMetadata',{});text=data['candidates'][0]['content']['parts'][0]['text'];u={'input_tokens':usage.get('promptTokenCount',0),'output_tokens':usage.get('candidatesTokenCount',0)}
    return text,u,model

def _parse(text):
    text=(text or '').strip()
    if text.startswith('```'):text=text.split('\n',1)[-1].rsplit('```',1)[0].strip()
    try:
        value=json.loads(text);return value if isinstance(value,dict) else {'rationale':text}
    except json.JSONDecodeError:return {'rationale':text}

def generate(evidence:dict,cache_dir:Path,run_id:str='',cache_only:bool=False,cache_sources:list[Path]|None=None,force_refresh:bool=False)->tuple[dict|None,dict]:
    payload=json.dumps(evidence,sort_keys=True,separators=(',',':'))
    cache_name=hashlib.sha256(payload.encode()).hexdigest()+'.json'
    cache_path=cache_dir/cache_name
    candidates=[cache_path]+[source/cache_name for source in (cache_sources or [])]
    found=None if force_refresh else next((path for path in candidates if path.is_file()),None)
    if found:
        saved=json.loads(found.read_text(encoding='utf-8'))
        provider=saved.get('provider','unknown');model=saved.get('model','unknown')
        rec={'run_id':run_id,'kind':'text','provider':provider,'model':model,'status':'cache_hit','cache_hit':True,'source_cache':found.parent.name,'input_tokens':0,'output_tokens':0,'fallback':False}
        return saved['content'],{'provider':provider,'model':model,'input_tokens':0,'output_tokens':0,'cache_hit':True,'fallback':False,'records':[rec]}
    if cache_only:
        rec={'run_id':run_id,'kind':'text','provider':'cache','model':None,'status':'cache_miss','cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':False}
        return None,{'provider':'cache','model':None,'input_tokens':0,'output_tokens':0,'cache_hit':False,'fallback':False,'records':[rec]}
    providers=provider_chain()
    cache_dir.mkdir(parents=True,exist_ok=True)
    prompt=('Return only JSON with keys rationale (string), creative_text (array of objects with proposed_change and reason), '
      'and comparison_text (array of strings). Keep arrays aligned to the supplied evidence arrays. Rephrase only; preserve facts, '
      'recommendations, thresholds, citations, amounts, and decisions exactly. Do not add facts or numbers. Evidence:\n'+payload)
    cache_dir.mkdir(parents=True,exist_ok=True)
    records=[];errors=[]
    for provider_index,(provider,model) in enumerate(providers):
        key=api_key(provider)
        if not key:
            records.append({'run_id':run_id,'kind':'text','provider':provider,'model':model,'status':'skipped_missing_key','cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':provider_index>0})
            errors.append(f'{provider}: key missing');continue
        for attempt in range(1,4):
            try:
                raw,usage,used_model=_call(provider,model,key,prompt)
            except urllib.error.HTTPError as exc:
                retryable=exc.code in (408,429,500,502,503,504)
                errors.append(f'{provider}: HTTP {exc.code}')
                records.append({'run_id':run_id,'kind':'text','provider':provider,'model':model,'status':'http_error','http_status':exc.code,'attempt':attempt,'cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':provider_index>0})
                if not retryable:break
            except (urllib.error.URLError,TimeoutError,OSError,ValueError,KeyError) as exc:
                errors.append(f'{provider}: {type(exc).__name__}')
                records.append({'run_id':run_id,'kind':'text','provider':provider,'model':model,'status':'error','error_type':type(exc).__name__,'attempt':attempt,'cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':provider_index>0})
            else:
                content=_parse(raw)
                record={'run_id':run_id,'kind':'text','provider':provider,'model':used_model,'status':'success','cache_hit':False,'input_tokens':int(usage.get('input_tokens') or 0),'output_tokens':int(usage.get('output_tokens') or 0),'attempt':attempt,'fallback':provider_index>0}
                records.append(record)
                cache_path.parent.mkdir(parents=True,exist_ok=True)
                cache_path.write_text(json.dumps({'content':content,'provider':provider,'model':used_model},ensure_ascii=False),encoding='utf-8')
                return content,{'provider':provider,'model':used_model,'input_tokens':record['input_tokens'],'output_tokens':record['output_tokens'],'cache_hit':False,'fallback':provider_index>0,'attempts':attempt,'records':records}
            if attempt<3:time.sleep(.5*(2**(attempt-1))+random.uniform(0,.25))
    message='Text provider attempts failed. No deterministic text was substituted. Re-run the same command to resume: successful case responses are cached. Details: '+'; '.join(errors)
    raise ResumableProviderError(message,records)
