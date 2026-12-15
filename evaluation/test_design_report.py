"""Render a read-only comparison between the recorded pre-repair objects and main.py output."""
from __future__ import annotations
import csv,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BEFORE={
 'case_93':[
  {'status':'analyzed','comparison_id':'ab-test_93','arms':['arm_01','arm_02'],'varied':['full-ad comparison'],'held_fixed':['Same eligible randomized audience, placement, delivery dates and qualifying cohort. Offer and destination held fixed.'],'finding':'Full-ad comparison; records do not isolate individual creative components. Arm results reflect only delivery-linked reports available at the cutoff.','arm_results':[{'arm_id':'arm_01','delivery_ids':['delivery_1998'],'spend_usd':703.52,'qualifying_outcomes':74,'cost_per_outcome':9.507,'secondary_rate_percent':4.7619,'secondary_numerator':24,'secondary_denominator':504,'meets_limit':True},{'arm_id':'arm_02','delivery_ids':['delivery_1999'],'spend_usd':703.52,'qualifying_outcomes':100,'cost_per_outcome':7.0352,'secondary_rate_percent':5.9701,'secondary_numerator':32,'secondary_denominator':536,'meets_limit':True}],'language_test':False,'language_test_valid':None},
  {'status':'proposed','comparison_id':None,'arms':['current one creative element','proposed one creative element'],'varied':['one creative element'],'held_fixed':['audience','placement','offer','measurement window'],'decision_rule':'Same randomized audience, placement, delivery dates, and qualifying cohort were maintained. Offer and destination remained constant.','available_for_test_usd':0.0,'estimated_cost_usd':None,'fits_budget':None,'basis_ad_id':'ad_214','basis_scope_id':'scope_1108','fits_deadline':None,'timing_note':'Delivery and reporting duration are not stated, so deadline fit is unknown.'}],
 'case_115':[{'status':'proposed','comparison_id':None,'arms':['current one creative element','proposed one creative element'],'varied':['one creative element'],'held_fixed':['audience','placement','offer','measurement window'],'decision_rule':'Evaluate a test between the current creative element and a proposed creative element, keeping audience, placement, offer, and measurement window constant, to determine if a 15% increase in confirmed outcomes is achievable while maintaining a secondary metric of 6% or less.','available_for_test_usd':0.0,'estimated_cost_usd':None,'fits_budget':None,'basis_ad_id':'ad_11','basis_scope_id':'scope_705','fits_deadline':None,'timing_note':'Delivery and reporting duration are not stated, so deadline fit is unknown.'}],
 'case_535':[{'status':'proposed','comparison_id':None,'arms':['current one creative element','proposed one creative element'],'varied':['one creative element'],'held_fixed':['audience','placement','offer','measurement window'],'decision_rule':'Switch if the cost per outcome decreases by 15% or more from $8.26 and the secondary metric stays at or below 5% after both options have stabilized.','available_for_test_usd':0.0,'estimated_cost_usd':None,'fits_budget':None,'basis_ad_id':'ad_64','basis_scope_id':'scope_605','fits_deadline':None,'timing_note':'Delivery and reporting duration are not stated, so deadline fit is unknown.'}]}

def main():
    rows={r['case_id']:r for r in csv.DictReader((ROOT/'output.csv').open(encoding='utf-8-sig',newline=''))}
    output=[]
    output += ['# Proposed-test design: prior output vs. main.py cache-only run','',
      'The “before” cells below reproduce the invalid objects captured from the pre-repair output. The “after” cells are read directly from the CSV produced by `py code\\main.py --cache-only`. This report generator reads output.csv and never writes to it. No model or vision provider calls were made for the cache-only run.','',
      '## Original 21 invalid_test_design cases','',
      '- Asked for a test: 15 — case_138, case_229, case_241, case_249, case_304, case_305, case_366, case_388, case_391, case_435, case_454, case_541, case_579, case_600, case_93.',
      '- Did not ask: 6 — case_115, case_430, case_468, case_531, case_535, case_562. Cases 115 and 535 now have no proposed test.',
      '- case_366 was conditional: “only if the current cohort has a settled count of zero.” The available ad_28 evidence is pending in scope_517 and confirmed at 10 outcomes in scope_518; the condition is not met, so no test is emitted.',
      '', '## case_93 creative recommendations','',
      'The existing vision citation `vision:ad_215:0` refers to `iphone-trade-in-1446205074020714.jpg`. It explicitly describes the rear triple-lens camera module, flash and sensor, silver Apple logo, and front pill-shaped cutout with the layered screen graphic. The visual description came from the prior run cache; this dry-run made no vision call.','',
      '```json',json.dumps(json.loads(rows['case_93']['creative_recommendations_json']),indent=2,ensure_ascii=False),'```','']
    for cid in ('case_93','case_115','case_535'):
        after=json.loads(rows[cid]['comparisons_json'])
        output += [f'## {cid} comparisons_json before','', '```json',json.dumps(BEFORE[cid],indent=2,ensure_ascii=False),'```','',f'## {cid} comparisons_json after','', '```json',json.dumps(after,indent=2,ensure_ascii=False),'```','']
    output += ['## Invariants and cache readiness','',
      '- Allocation changes: 0. Model application checks `allocations` and `unallocated` around the call; the test-design changes are built before the call and cannot be changed by model prose.',
      '- Prior actual run: 20 of 50 media-dependent cases had visual citations. Among the other 30: 25 were blocked only by the 24-call vision hard cap; 2 (case_293 and case_442) had a cap-blocked selected creative plus another missing asset; 1 (case_236) had only a missing asset; 2 (case_642 and case_643) had no candidate selected. The cap-blocked creatives were cases case_171, case_216, case_241, case_246, case_249, case_268, case_275, case_293, case_305, case_376, case_379, case_388, case_391, case_394, case_409, case_435, case_442, case_452, case_455, case_456, case_536, case_579, case_581, case_595, case_627, case_638, and case_639.',
      '- That prior run recorded 59 frame/image descriptions blocked by the hard cap. Covering all candidates would require up to 59 additional vision calls; increasing the per-run hard cap from 24 to its configured maximum 72 allows at most 48 more actual calls, so 11 candidates would still remain. Cached descriptions do not consume calls.',
      '- This cache-only run made 0 provider calls. In this execution environment, it reused 13 matching vision descriptions; 11 additional selected frames hit the zero-call cap. Twenty-two video inspections recorded local `ffprobe`/`ffmpeg` `FileNotFoundError`; this is an execution-host tooling issue and did not trigger a provider call.',
      '- Cache-only text check: 371 cases have no exact evidence-hash cache entry and need a fresh text generation; 51 cached responses failed validation (50 comparison array length mismatches, 1 missing rationale); 78 cached responses passed. Therefore, 422 cases need at least one new text call in a real run. Retries or fallback may increase total provider attempts.',
      '- No code outside `src/main.py` writes output.csv. The previous comparison-only patcher was deleted. The CSV in this checkout was regenerated by the normal `main.py` pipeline.','']
    (ROOT/'code'/'evaluation'/'test_design_changes.md').write_text('\n'.join(output),encoding='utf-8')
    print('Wrote code/evaluation/test_design_changes.md; output.csv was read only.')

if __name__=='__main__':main()
