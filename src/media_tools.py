"""Local media checks and cached, resumable vision calls."""
from __future__ import annotations
import base64,hashlib,json,random,subprocess,time,urllib.error,urllib.request
from pathlib import Path
from .providers import api_key,provider_chain
from .llm import ResumableProviderError

def check_media_exists(media_path:str|None,data_root:Path)->Path|None:
    if not media_path:return None
    root=data_root.resolve()
    for candidate in str(media_path).splitlines():
        candidate=candidate.strip()
        if not candidate:continue
        path=(root/candidate).resolve()
        try:path.relative_to(root)
        except ValueError:continue
        if path.is_file():return path
    return None

def probe_video(path:Path)->dict:
    result=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height','-of','json',str(path)],capture_output=True,text=True,timeout=20,check=True)
    return json.loads(result.stdout)

def extract_video_frames(path:Path,start_ms:int,end_ms:int,output_dir:Path,count:int=3)->list[dict]:
    count=max(1,min(3,int(count)));start=max(0,int(start_ms));end=max(start,int(end_ms))
    times=[start] if count==1 or end==start else [round(start+(end-start)*i/(count-1)) for i in range(count)]
    output_dir.mkdir(parents=True,exist_ok=True);frames=[]
    for ms in times:
        target=output_dir/f'{path.stem}_{ms}.jpg'
        # -ss before the input seeks in the original asset timeline; ms is preserved in the citation/cache key.
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',f'{ms/1000:.3f}','-i',str(path),'-frames:v','1','-q:v','2',str(target)],capture_output=True,text=True,timeout=30,check=True)
        if target.is_file():frames.append({'path':target,'timestamp_ms':ms})
    return frames

def vision_available():return any(bool(api_key(p)) for p,_ in provider_chain())

def _vision_call(provider:str,model:str,key:str,mime:str,encoded:str)->tuple[str,dict,str]:
    prompt='Describe only visible creative elements and readable text. Do not infer performance, audience, location, or offer details that are not visible. Keep it concise.'
    if provider=='openai':
        body={'model':model,'messages':[{'role':'user','content':[{'type':'text','text':prompt},{'type':'image_url','image_url':{'url':f'data:{mime};base64,{encoded}','detail':'high'}}]}],'temperature':0}
        url='https://api.openai.com/v1/chat/completions';headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'}
    else:
        body={'contents':[{'parts':[{'text':prompt},{'inline_data':{'mime_type':mime,'data':encoded}}]}],'generationConfig':{'temperature':0}}
        url=f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}';headers={'Content-Type':'application/json'}
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers=headers)
    with urllib.request.urlopen(req,timeout=40) as resp:data=json.loads(resp.read())
    if provider=='openai':
        usage=data.get('usage',{});text=data['choices'][0]['message']['content'];tokens={'input_tokens':usage.get('prompt_tokens',0),'output_tokens':usage.get('completion_tokens',0)}
    else:
        usage=data.get('usageMetadata',{});text=data['candidates'][0]['content']['parts'][0]['text'];tokens={'input_tokens':usage.get('promptTokenCount',0),'output_tokens':usage.get('candidatesTokenCount',0)}
    return text,tokens,model

def describe_image(image:Path,ad_id:str,start_ms:int,cache_dir:Path,state:dict|None=None,run_id:str='')->tuple[str|None,dict]:
    cache_key=f'{ad_id}|{int(start_ms)}';digest=hashlib.sha256(cache_key.encode()).hexdigest();cache_dir.mkdir(parents=True,exist_ok=True);cache_path=cache_dir/(digest+'.json')
    if cache_path.is_file():
        saved=json.loads(cache_path.read_text(encoding='utf-8'));usage=saved.get('usage',{});provider=usage.get('provider','unknown');model=usage.get('model','unknown')
        record={'run_id':run_id,'kind':'vision','provider':provider,'model':model,'status':'cache_hit','cache_hit':True,'input_tokens':0,'output_tokens':0,'fallback':False,'cache_key':cache_key}
        return saved['description'],{'provider':provider,'model':model,'input_tokens':0,'output_tokens':0,'cache_hit':True,'fallback':False,'cache_key':cache_key,'records':[record]}
    state=state if state is not None else {'calls':0,'max_calls':0}
    if int(state.get('calls',0))>=int(state.get('max_calls',0)):
        record={'run_id':run_id,'kind':'vision','provider':'skipped','model':None,'status':'cap_reached','cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':False,'cache_key':cache_key}
        return None,{'provider':'skipped','cache_hit':False,'fallback':'vision hard cap reached','cache_key':cache_key,'records':[record]}
    providers=provider_chain();mime={'.jpg':'image/jpeg','.jpeg':'image/jpeg','.png':'image/png','.webp':'image/webp'}.get(image.suffix.lower())
    if not mime:raise ValueError(f'Unsupported vision image type: {image.suffix}')
    encoded=base64.b64encode(image.read_bytes()).decode('ascii');records=[];errors=[]
    for provider_index,(provider,model) in enumerate(providers):
        key=api_key(provider)
        if not key:
            errors.append(f'{provider}: key missing');records.append({'run_id':run_id,'kind':'vision','provider':provider,'model':model,'status':'skipped_missing_key','cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':provider_index>0,'cache_key':cache_key});continue
        for attempt in range(1,4):
            if int(state.get('calls',0))>=int(state.get('max_calls',0)):
                records.append({'run_id':run_id,'kind':'vision','provider':'skipped','model':None,'status':'cap_reached','cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':False,'cache_key':cache_key})
                return None,{'provider':'skipped','cache_hit':False,'fallback':'vision hard cap reached','cache_key':cache_key,'records':records}
            state['calls']=int(state.get('calls',0))+1
            try:
                description,usage,used_model=_vision_call(provider,model,key,mime,encoded)
                record={'run_id':run_id,'kind':'vision','provider':provider,'model':used_model,'status':'success','attempt':attempt,'cache_hit':False,'input_tokens':int(usage.get('input_tokens') or 0),'output_tokens':int(usage.get('output_tokens') or 0),'fallback':provider_index>0,'cache_key':cache_key};records.append(record)
                cache_path.parent.mkdir(parents=True,exist_ok=True)
                cache_path.write_text(json.dumps({'description':description,'usage':{'provider':provider,'model':used_model,'input_tokens':record['input_tokens'],'output_tokens':record['output_tokens']}},ensure_ascii=False),encoding='utf-8')
                return description,{'provider':provider,'model':used_model,'input_tokens':record['input_tokens'],'output_tokens':record['output_tokens'],'attempts':attempt,'cache_hit':False,'fallback':provider_index>0,'cache_key':cache_key,'records':records}
            except urllib.error.HTTPError as exc:
                errors.append(f'{provider}: HTTP {exc.code}');records.append({'run_id':run_id,'kind':'vision','provider':provider,'model':model,'status':'http_error','http_status':exc.code,'attempt':attempt,'cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':provider_index>0,'cache_key':cache_key})
                if exc.code not in (408,429,500,502,503,504):break
            except (urllib.error.URLError,TimeoutError,OSError,ValueError,KeyError) as exc:
                errors.append(f'{provider}: {type(exc).__name__}');records.append({'run_id':run_id,'kind':'vision','provider':provider,'model':model,'status':'error','error_type':type(exc).__name__,'attempt':attempt,'cache_hit':False,'input_tokens':0,'output_tokens':0,'fallback':provider_index>0,'cache_key':cache_key})
            if attempt<3:time.sleep(.5*(2**(attempt-1))+random.uniform(0,.25))
    message='Vision provider attempts failed. No visual claim was substituted. Re-run the same command to resume: successful image descriptions are cached. Details: '+'; '.join(errors)
    raise ResumableProviderError(message,records)
