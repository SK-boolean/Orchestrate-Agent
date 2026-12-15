"""Stable UTF-8 CSV and submission archive writing."""
from __future__ import annotations
import csv,json,zipfile
from pathlib import Path

HEADER=['case_id','allocations_json','unallocated_budget_usd','decision_metrics_json','creative_recommendations_json','comparisons_json','evidence_refs_json','rationale']
def write_csv(rows,path):
    with open(path,'w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(HEADER)
        for x in rows:
            cells=[x['case_id'],json.dumps(x['allocations'],ensure_ascii=False,separators=(',',':')),x['unallocated'],json.dumps(x['metrics'],ensure_ascii=False,separators=(',',':')),json.dumps(x['creative'],ensure_ascii=False,separators=(',',':')),json.dumps(x['comparisons'],ensure_ascii=False,separators=(',',':')),json.dumps(x['evidence'],ensure_ascii=False,separators=(',',':')),x['rationale']]
            w.writerow([str(v).replace('\r',' ').replace('\n',' ').strip() if isinstance(v,str) else v for v in cells])

def validate_csv(path,expected_ids):
    with open(path,'r',encoding='utf-8',newline='') as f:
        if f.read(1)=='\ufeff':raise ValueError('CSV must not contain a BOM')
        f.seek(0); raw=f.read()
        if '\r' in raw.replace('\r\n',''):raise ValueError('CSV must use LF line endings')
        f.seek(0); reader=csv.DictReader(f)
        if reader.fieldnames!=HEADER:raise ValueError('CSV header mismatch')
        rows=list(reader)
    if [x['case_id'] for x in rows]!=list(expected_ids):raise ValueError('CSV case_id coverage or ordering mismatch')
    for row in rows:
        if any('\n' in v or '\r' in v for v in row.values()):raise ValueError('newline in CSV cell')
        for col in HEADER:
            if col.endswith('_json'):
                parsed=json.loads(row[col])
                if not isinstance(parsed,list):raise ValueError(f'{col} must contain a JSON array')
    return {'rows':len(rows),'json_cells':len(rows)*sum(x.endswith('_json') for x in HEADER),'bom':False,'line_endings':'LF'}
def write_zip(root):
    dest=root/'code.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for p in (root/'code').rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts or p.suffix in ('.pyc','.env'):continue
            z.write(p,p.relative_to(root/'code').as_posix())
        for p in (root/'evaluation').rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            z.write(p,('evaluation/'+p.relative_to(root/'evaluation').as_posix()))
    return dest
