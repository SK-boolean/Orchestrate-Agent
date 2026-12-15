import csv,json
from pathlib import Path
from src.render import HEADER,write_csv,validate_csv

def test_generated_csv_has_compact_json_single_line_cells_and_exact_header(tmp_path):
    row={'case_id':'case_test','allocations':[],'unallocated':12,'metrics':[],'creative':[],'comparisons':[],'evidence':[],'rationale':'line one\nline two'}
    path=tmp_path/'output.csv'; write_csv([row],path)
    result=validate_csv(path,['case_test'])
    assert result['rows']==1 and result['json_cells']==5
    raw=path.read_bytes(); assert not raw.startswith(b'\xef\xbb\xbf') and b'\r' not in raw
    with path.open(encoding='utf-8',newline='') as f:
        parsed=csv.DictReader(f); assert parsed.fieldnames==HEADER; out=next(parsed)
    assert out['rationale']=='line one line two'
    assert json.loads(out['allocations_json'])==[]
