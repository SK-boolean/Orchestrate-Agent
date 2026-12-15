"""SQLite retrieval with strict case-scope isolation and as-of filtering."""
from __future__ import annotations
import csv, json, sqlite3
from pathlib import Path
from typing import Any
from .media_tools import check_media_exists as _check_media_exists,probe_video as _probe_video,extract_video_frames as _extract_video_frames,describe_image as _describe_image

TABLES={
 'case_scopes':'case_scopes','delivery_report':'delivery_report','ads':'ads',
 'outcome_reports':'outcome_reports','secondary_reports':'secondary_reports',
 'ad_limits':'ad_limits','ab_tests':'ab_tests','video_segment_metrics':'video_segment_metrics'}
def read_table(root:Path, name:str)->list[dict[str,Any]]:
    path=root/(name+'.sqlite')
    if not path.exists(): return []
    con=sqlite3.connect(path); con.row_factory=sqlite3.Row
    try: return [dict(r) for r in con.execute('select * from '+TABLES[name])]
    finally: con.close()
def le(a,b): return bool(a and b and str(a)[:10]<=str(b)[:10])
def jsonable(x): return json.loads(json.dumps(x,default=str))

class Retriever:
    def __init__(self, root:Path, trace_path:Path|None=None):
        self.root=root; self.tables={n:read_table(root,n) for n in TABLES}; self.briefs={}
        bp=root/'campaign_briefs'
        if bp.exists(): self.briefs={p.stem:p.read_text(encoding='utf-8') for p in bp.glob('*.md')}
        self.ads={x['ad_id']:x for x in self.tables['ads']}; self.calls=[]; self.trace_path=trace_path; self.vision_state={'calls':0,'max_calls':0}; self.media_cache=root.parent/'code'/'evaluation'/'media_cache'; self.media_enabled=True;self.usage_sink=None;self.current_case_id=None
        rp=root/'marketing_requests.csv'
        self.requests={x['case_id']:x for x in csv.DictReader(open(rp,encoding='utf-8-sig',newline=''))} if rp.exists() else {}
    def _log(self,tool,args,records,ids=None):
        rows=list(records); self.calls.append({'tool':tool,'arguments':args,'returned_ids':list(ids if ids is not None else [self._id(r) for r in rows if self._id(r)]),'returned_records':[{'source_id':self._id(r),'delivery_id':r.get('delivery_id'),'scope_id':r.get('scope_id'),'reported_on':r.get('reported_on'),'segment_start_ms':r.get('segment_start_ms'),'segment_end_ms':r.get('segment_end_ms')} for r in rows if self._id(r)]}); return rows
    @staticmethod
    def _id(r):
        for k in ('report_id','limit_id','segment_report_id','delivery_id','scope_id','comparison_id','arm_id','ad_id'): 
            if r.get(k) is not None:return r[k]
        return None
    def get_brief(self,campaign_id):
        body=self.briefs.get(campaign_id)
        self._log('get_brief',{'campaign_id':campaign_id},[],[campaign_id] if body else [])
        return body
    def get_request(self,case_id):
        row=self.requests.get(case_id)
        self._log('get_request',{'case_id':case_id},[{'case_id':case_id}] if row else [],[case_id] if row else [])
        return row
    def get_case_scopes(self,case_id):
        r=[x for x in self.tables['case_scopes'] if x['case_id']==case_id]
        return self._log('get_case_scopes',{'case_id':case_id},r,[case_id]+[x['scope_id'] for x in r])
    def query_performance(self,scope_id,as_of):
        r=[x for x in self.tables['delivery_report'] if x['scope_id']==scope_id and le(x['delivery_date'],as_of) and self.ads.get(x['ad_id'],{}).get('ad_source')=='campaign']
        return self._log('query_performance',{'scope_id':scope_id,'as_of':as_of},r,[x['delivery_id'] for x in r])
    def get_outcome_and_secondary(self,delivery_id,as_of):
        o=[x for x in self.tables['outcome_reports'] if x['delivery_id']==delivery_id and le(x['reported_on'],as_of)]
        s=[x for x in self.tables['secondary_reports'] if x['delivery_id']==delivery_id and le(x['reported_on'],as_of)]
        for group in (o,s): group.sort(key=lambda x:x['reported_on'])
        self._log('get_outcome_and_secondary',{'delivery_id':delivery_id,'as_of':as_of},o+s,[delivery_id]+[x['report_id'] for x in o+s])
        return o,s
    def get_ad_limits(self,scope_id,ad_id,as_of):
        r=[x for x in self.tables['ad_limits'] if x['scope_id']==scope_id and x['ad_id']==ad_id and le(x['effective_on'],as_of) and le(x['reported_on'],as_of)]
        r.sort(key=lambda x:(x['effective_on'],x['reported_on']))
        return self._log('get_ad_limits',{'scope_id':scope_id,'ad_id':ad_id,'as_of':as_of},r,[x['limit_id'] for x in r])
    def get_ab_test(self,comparison_id,as_of):
        r=[x for x in self.tables['ab_tests'] if x['comparison_id']==comparison_id and le(x['reported_on'],as_of)]
        return self._log('get_ab_test',{'comparison_id':comparison_id,'as_of':as_of},r,[comparison_id]+[x['arm_id'] for x in r])
    def find_comparisons(self,case_id,as_of):
        scopes={x['scope_id'] for x in self.tables['case_scopes'] if x['case_id']==case_id}
        campaign=(self.requests.get(case_id) or {}).get('campaign_id')
        deliveries={x['delivery_id'] for x in self.tables['delivery_report'] if x['scope_id'] in scopes and le(x['delivery_date'],as_of) and self.ads.get(x['ad_id'],{}).get('ad_source')=='campaign' and (not campaign or self.ads.get(x['ad_id'],{}).get('campaign_id')==campaign)}
        rows={x['comparison_id'] for x in self.tables['ab_tests'] if x['delivery_id'] in deliveries and le(x['reported_on'],as_of)}
        records=[{'comparison_id':x} for x in sorted(rows)]
        return [x['comparison_id'] for x in self._log('find_comparisons',{'case_id':case_id,'as_of':as_of},records,sorted(rows))]
    def get_video_segments(self,delivery_id,as_of):
        r=[x for x in self.tables['video_segment_metrics'] if x['delivery_id']==delivery_id and le(x['reported_on'],as_of)]
        return self._log('get_video_segments',{'delivery_id':delivery_id,'as_of':as_of},r,[x['segment_report_id'] for x in r])
    def inspect_creative(self,ad_id):
        a=self.ads.get(ad_id); result=None
        if a:
            result={k:a.get(k) for k in ('ad_id','ad_copy','cta','media_path','brand')}
            media=_check_media_exists(a.get('media_path'),self.root)
            result['media_exists']=bool(media)
        self._log('inspect_creative',{'ad_id':ad_id},[],[ad_id] if result else [])
        return result
    def check_media_exists(self,media_path):
        path=_check_media_exists(media_path,self.root); self._log('check_media_exists',{'media_path':media_path},[],[media_path] if path else [])
        return path
    def probe_video(self,path):
        result=_probe_video(path); self._log('probe_video',{'path':path.name},[],[f'probe:{path.name}']); return result
    def extract_video_frames(self,path,start_ms,end_ms,count=3):
        frames=_extract_video_frames(path,start_ms,end_ms,self.media_cache/'frames',count)
        self._log('extract_video_frames',{'ad_id':path.stem,'start_ms':start_ms,'end_ms':end_ms,'count':count},[],[f"frame:{path.stem}:{x['timestamp_ms']}" for x in frames]); return frames
    def describe_image(self,image,ad_id,start_ms):
        try:description,usage=_describe_image(image,ad_id,start_ms,self.media_cache/'vision',self.vision_state)
        except Exception:raise
        records=usage.get('records',[])
        for record in records:record['case_id']=self.current_case_id
        if self.usage_sink and records:self.usage_sink(records)
        self._log('describe_image',{'ad_id':ad_id,'start_ms':start_ms,'cache_hit':usage.get('cache_hit',False)},[],[f'vision:{ad_id}:{start_ms}'] if description else [])
        return description,usage
    def save_trace(self,case_id,extra=None):
        if self.trace_path:
            self.trace_path.parent.mkdir(parents=True,exist_ok=True)
            self.trace_path.write_text(json.dumps({'case_id':case_id,'calls':self.calls,'scope_leak_events':[],'extra':extra or {}},ensure_ascii=False)+'\n',encoding='utf-8')
    def close(self): self.calls=[]
