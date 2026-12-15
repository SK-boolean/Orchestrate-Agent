# Evaluation

## Scored run

- Cases: 500 / 500
- PASS: 398; WARN: 102; FAIL: 0
- WARN reasons (case counts, multi-label): {'funded unclear: creative_market_matches_scope': 39, 'pending report affects unallocated budget': 32, 'funded unclear: cta_audience_placement_fit': 37}.
- Cutoff and trace scope checks clean: 500/500; scope-leak cases: 0.
- True prior-day cutoff re-plans retrieved no post-cutoff reports: 500/500; allocation changed in 35 cases relative to the current cutoff.
- Question evidence needs (overlap allowed): timestamp 30; image detail 42; copy line 7; peer benchmark 57.
- Local media: 88/88 referenced creative files exist; missing paths: none. Media inspection follows the selected run mode. Missing files or unavailable local video tools generate no visual claims.
- Creative market check vs. zero-cap "other market" ad-limit reasons: precision 1.000, recall 1.000 over 3 labeled rows; ad_71 passes scope_63 (Nashik) and fails Parbhani scopes (regression test).
- Consistency checks pass/fail/unclear: 5987/27/282; creative-market pass/fail/unclear: 1440/4/130.
- case_52 ad_71/scope_191 market check: pass; card action/reason: fund / 48 confirmed outcomes; cost per outcome $7.34; secondary 9.17% <= 10.0%..
- Media-dependent cases: 50; cases with a visual citation: 47; vision calls/cache hits: 144/48.
- Media-dependent cases without a visual citation: 3; hard-cap only: 0; hard-cap and missing-asset: 0; missing asset only: 1; no candidate selected: 2. Raising the cap for the existing selection would permit up to 0 additional frame/image calls (one per recorded cap-reached item).
- Cached text needing a fresh call: 0; cache misses 0, cached responses rejected by verification 0.
- Cached-response rejection subchecks: none.
- Pending-outcome cases with a reserve-release rule in the rationale: 4/31.
- Unfunded cases by reason: {'outcomes pending': 10, 'secondary failed': 1, 'all blocked': 2} (total 13).
- Output validation: invalid JSON cells 0; budget arithmetic failures 0; funded secondary-limit breaches 0; funded ad-limit breaches 0.
- Zero-repair plans: 500/500 (100.0%).
- Proposed-test requests: 136; cases: case_100, case_106, case_109, case_113, case_119, case_121, case_122, case_124, case_126, case_127, case_131, case_138, case_143, case_153, case_160, case_165, case_168, case_170, case_172, case_176, case_182, case_190, case_192, case_193, case_195, case_205, case_207, case_210, case_216, case_219, case_221, case_224, case_228, case_229, case_232, case_233, case_235, case_236, case_241, case_246, case_249, case_257, case_260, case_263, case_264, case_268, case_281, case_283, case_300, case_304, case_305, case_313, case_319, case_320, case_328, case_331, case_332, case_333, case_352, case_355, case_359, case_366, case_371, case_374, case_375, case_376, case_377, case_379, case_383, case_384, case_386, case_388, case_391, case_392, case_394, case_397, case_401, case_402, case_404, case_406, case_407, case_409, case_412, case_414, case_416, case_432, case_435, case_446, case_451, case_452, case_454, case_455, case_456, case_459, case_465, case_482, case_488, case_490, case_494, case_495, case_50, case_500, case_515, case_523, case_525, case_533, case_536, case_541, case_55, case_570, case_571, case_578, case_579, case_588, case_592, case_595, case_598, case_600, case_601, case_61, case_610, case_612, case_618, case_627, case_628, case_629, case_631, case_68, case_71, case_72, case_78, case_82, case_83, case_86, case_91, case_93.
- Proposed-test failing subchecks: none; sub-check names are included verbatim in failing per-case reasons.
- 37-case sample allocation overlap (mean Jaccard): 1.000; metric match rate on comparable populated fields: 1.000. Allocation pairs differed for 0/37 samples; allocation amounts differed for 0/37. Unallocated share: current 24.4%, sample reference 24.4%. Wilson bounds rank options and inform risk tiers; settled point estimates determine funding eligibility.

## Prior-day replay differences

Changed allocations and newly visible linked records: 35 cases. Every change is linked to report IDs listed below; the prior-day replay omits those newly reported/effective records, while the current-cutoff run uses confirmed evidence available by its cutoff. The one-day replay is diagnostic and does not override the request's as_of funding rule.

| case_id | newly visible record(s) linked to changed pair |
|---|---|
| case_43 | ad-limit_71 [ad_limit], outcome-report_1643 [outcome] |
| case_70 | ad-limit_73 [ad_limit], outcome-report_1703 [outcome] |
| case_71 | ad-limit_819 [ad_limit], ad-limit_820 [ad_limit], outcome-report_5234 [outcome], outcome-report_5235 [outcome] |
| case_74 | ad-limit_74 [ad_limit], outcome-report_1708 [outcome] |
| case_78 | ad-limit_927 [ad_limit], ad-limit_928 [ad_limit], outcome-report_5270 [outcome], outcome-report_5271 [outcome] |
| case_81 | ad-limit_75 [ad_limit], outcome-report_1720 [outcome], secondary-report_922 [secondary], secondary-report_923 [secondary] |
| case_93 | ad-limit_903 [ad_limit], ad-limit_904 [ad_limit], outcome-report_5262 [outcome], outcome-report_5263 [outcome] |
| case_114 | ad-limit_80 [ad_limit], outcome-report_1783 [outcome] |
| case_126 | ad-limit_807 [ad_limit], ad-limit_808 [ad_limit], outcome-report_5230 [outcome], outcome-report_5231 [outcome] |
| case_127 | ad-limit_795 [ad_limit], ad-limit_796 [ad_limit], outcome-report_5226 [outcome], outcome-report_5227 [outcome] |
| case_177 | ad-limit_89 [ad_limit], outcome-report_1911 [outcome] |
| case_192 | ad-limit_825 [ad_limit], ad-limit_826 [ad_limit], outcome-report_5236 [outcome], outcome-report_5237 [outcome] |
| case_216 | ad-limit_783 [ad_limit], ad-limit_784 [ad_limit], outcome-report_5222 [outcome], outcome-report_5223 [outcome] |
| case_227 | ad-limit_92 [ad_limit], secondary-report_1045 [secondary] |
| case_228 | ad-limit_813 [ad_limit], ad-limit_814 [ad_limit], outcome-report_5232 [outcome], outcome-report_5233 [outcome] |
| case_246 | ad-limit_855 [ad_limit], ad-limit_856 [ad_limit], outcome-report_5246 [outcome], outcome-report_5247 [outcome] |
| case_249 | ad-limit_771 [ad_limit], ad-limit_772 [ad_limit], outcome-report_5218 [outcome], outcome-report_5219 [outcome] |
| case_253 | ad-limit_96 [ad_limit], outcome-report_2066 [outcome] |
| case_268 | ad-limit_831 [ad_limit], ad-limit_832 [ad_limit], outcome-report_5238 [outcome], outcome-report_5239 [outcome] |
| case_305 | ad-limit_891 [ad_limit], ad-limit_892 [ad_limit], outcome-report_5258 [outcome], outcome-report_5259 [outcome] |
| case_348 | ad-limit_105 [ad_limit], outcome-report_2254 [outcome] |
| case_376 | ad-limit_843 [ad_limit], ad-limit_844 [ad_limit], outcome-report_5242 [outcome], outcome-report_5243 [outcome] |
| case_379 | ad-limit_861 [ad_limit], ad-limit_862 [ad_limit], outcome-report_5248 [outcome], outcome-report_5249 [outcome] |
| case_409 | ad-limit_897 [ad_limit], ad-limit_898 [ad_limit], outcome-report_5260 [outcome], outcome-report_5261 [outcome] |
| case_418 | ad-limit_109 [ad_limit], outcome-report_2377 [outcome] |
| case_422 | ad-limit_111 [ad_limit], outcome-report_2393 [outcome] |
| case_454 | ad-limit_909 [ad_limit], ad-limit_910 [ad_limit], outcome-report_5264 [outcome], outcome-report_5265 [outcome] |
| case_456 | ad-limit_789 [ad_limit], ad-limit_790 [ad_limit], outcome-report_5224 [outcome], outcome-report_5225 [outcome] |
| case_522 | ad-limit_116 [ad_limit], secondary-report_1297 [secondary] |
| case_535 | ad-limit_118 [ad_limit], outcome-report_2591 [outcome] |
| case_536 | ad-limit_849 [ad_limit], ad-limit_850 [ad_limit], outcome-report_5244 [outcome], outcome-report_5245 [outcome] |
| case_588 | ad-limit_933 [ad_limit], ad-limit_934 [ad_limit], outcome-report_5272 [outcome], outcome-report_5273 [outcome] |
| case_612 | ad-limit_801 [ad_limit], ad-limit_802 [ad_limit], outcome-report_5228 [outcome], outcome-report_5229 [outcome] |
| case_627 | ad-limit_837 [ad_limit], ad-limit_838 [ad_limit], outcome-report_5240 [outcome], outcome-report_5241 [outcome] |
| case_634 | ad-limit_129 [ad_limit], outcome-report_2761 [outcome] |

## Unfunded cases

| reason | cases |
|---|---:|
| all blocked | 2 |
| outcomes pending | 10 |
| secondary failed | 1 |

## WARN reason counts

| reason | cases |
|---|---:|
| funded unclear: creative_market_matches_scope | 39 |
| funded unclear: cta_audience_placement_fit | 37 |
| pending report affects unallocated budget | 32 |

## Fault injection

Caught 8/8 fault types (100.0%).

| Fault | Caught | Signals |
|---|---|---|
| post_as_of_report | yes | post_as_of_retrieval |
| swapped_delivery_id | yes | delivery_join_mismatch |
| ineligible_scope | yes | ineligible_scope |
| over_cap | yes | ad_cap_or_capacity, aggregate_scope_cap, budget_arithmetic, scope_cap |
| secondary_breach | yes | secondary_breach |
| wrong_unallocated | yes | budget_arithmetic |
| fabricated_timestamp | yes | fabricated_timestamp |
| test_cost_counted_in_unallocated | yes | budget_arithmetic |

## Per-case verdicts

| case_id | verdict | reasons | relevant steps |
|---|---|---|---|
| case_36 | **WARN** | funded ad ad_09 in scope_1379 has unclear creative_market_matches_scope evidence | scopes=1; metrics=2; funded=1; evidence_refs=14; pending=0 |
| case_37 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_38 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_41 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_43 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=16; pending=0 |
| case_44 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=14; pending=0 |
| case_46 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_47 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_48 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_49 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=4; metrics=4; funded=1; evidence_refs=27; pending=0 |
| case_50 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_52 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=30; pending=0 |
| case_54 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_55 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_57 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_58 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=3; funded=1; evidence_refs=29; pending=2 |
| case_59 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_60 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_61 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_62 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_63 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_64 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_65 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_67 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_68 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_70 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=16; pending=0 |
| case_71 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_72 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_73 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_74 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_75 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=26; pending=0 |
| case_76 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=19; pending=0 |
| case_77 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_78 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_80 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_81 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_82 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_83 | **WARN** | unallocated $78 may change when pending outcome report outcome-report_1724 settles 2026-04-27 | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_85 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_86 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_87 | **WARN** | unallocated $65 may change when pending outcome report outcome-report_1738 settles 2026-06-05 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_88 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_89 | **WARN** | funded ad ad_33 in scope_154 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_90 | **WARN** | funded ad ad_09 in scope_683 has unclear creative_market_matches_scope evidence | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_91 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_93 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_94 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=4; metrics=4; funded=1; evidence_refs=27; pending=0 |
| case_99 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_100 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_101 | **WARN** | funded ad ad_101 in scope_1113 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_102 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_103 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=25; pending=0 |
| case_106 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_107 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=26; pending=0 |
| case_109 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_111 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_112 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_113 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_114 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=16; pending=0 |
| case_115 | **WARN** | funded ad ad_09 in scope_704 has unclear creative_market_matches_scope evidence | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_116 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_117 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_118 | **WARN** | unallocated $78 may change when pending outcome report outcome-report_1793 settles 2026-11-09 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_119 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_121 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_122 | **WARN** | funded ad ad_102 in scope_325 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_123 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_124 | **WARN** | funded ad ad_114 in scope_381 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_126 | **WARN** | funded ad ad_199 in scope_1120 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=38; pending=0 |
| case_127 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_128 | **WARN** | funded ad ad_09 in scope_133 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_129 | **WARN** | unallocated $70 may change when pending outcome report outcome-report_1820 settles 2026-02-22 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_131 | **WARN** | funded ad ad_09 in scope_1125 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_132 | **WARN** | funded ad ad_09 in scope_1127 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_133 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_134 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_135 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_138 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=28; pending=0 |
| case_139 | **WARN** | unallocated $80 may change when pending outcome report outcome-report_1832 settles 2026-03-28 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_140 | **WARN** | funded ad ad_113 in scope_1133 has unclear cta_audience_placement_fit evidence | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_141 | **WARN** | funded ad ad_101 in scope_387 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_142 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_143 | **WARN** | funded ad ad_113 in scope_1385 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=2; funded=2; evidence_refs=19; pending=0 |
| case_145 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_147 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_148 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_149 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=16; pending=0 |
| case_150 | **WARN** | funded ad ad_51 in scope_724 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_151 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_152 | **WARN** | funded ad ad_33 in scope_1139 has unclear cta_audience_placement_fit evidence | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_153 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_155 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_156 | **WARN** | funded ad ad_09 in scope_725 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_157 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_158 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=14; pending=0 |
| case_160 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_161 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_162 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=25; pending=0 |
| case_164 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_165 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_166 | **WARN** | funded ad ad_179 in scope_223 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_168 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_169 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_170 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_171 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=24; pending=0 |
| case_172 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_173 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_175 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_176 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_177 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_178 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_179 | **WARN** | funded ad ad_09 in scope_409 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_180 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_182 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_183 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_184 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_188 | **WARN** | funded ad ad_33 in scope_1156 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=25; pending=0 |
| case_189 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=19; pending=1 |
| case_190 | **WARN** | funded ad ad_102 in scope_1159 has unclear cta_audience_placement_fit evidence | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_191 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_192 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_193 | **WARN** | funded ad ad_102 in scope_1164 has unclear cta_audience_placement_fit evidence | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_195 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_196 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_197 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_198 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_199 | **WARN** | funded ad ad_51 in scope_419 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_200 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_201 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_202 | **WARN** | funded ad ad_09 in scope_421 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_205 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_207 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=19; pending=0 |
| case_208 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_209 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=19; pending=0 |
| case_210 | **WARN** | unallocated $63 may change when pending outcome report outcome-report_1975 settles 2026-10-10 | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_211 | **WARN** | funded ad ad_51 in scope_770 has unclear creative_market_matches_scope evidence | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_212 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_213 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_214 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_215 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_216 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_217 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_218 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_219 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=29; pending=0 |
| case_221 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_222 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_224 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_225 | **WARN** | unallocated $75 may change when pending outcome report outcome-report_1989 settles 2026-05-22 | scopes=2; metrics=2; funded=1; evidence_refs=16; pending=1 |
| case_226 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_227 | **WARN** | unallocated $78 may change when pending outcome report outcome-report_2000 settles 2026-06-21 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_228 | **WARN** | funded ad ad_199 in scope_1174 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=38; pending=0 |
| case_229 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_231 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_232 | **WARN** | funded ad ad_101 in scope_440 has unclear cta_audience_placement_fit evidence; unallocated $68 may change when pending outcome report outcome-report_2018 settles 2026-07-25 | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=1 |
| case_233 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_234 | **WARN** | funded ad ad_114 in scope_788 has unclear creative_market_matches_scope evidence | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_235 | **WARN** | unallocated $65 may change when pending outcome report outcome-report_2026 settles 2026-01-18 | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_236 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=30; pending=0 |
| case_237 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=34; pending=0 |
| case_238 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=16; pending=0 |
| case_240 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_241 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_242 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_243 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_244 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_245 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_246 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_247 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_249 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=55; pending=0 |
| case_250 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_251 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_253 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_254 | **WARN** | unallocated $80 may change when pending outcome report outcome-report_2070 settles 2026-05-10 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_255 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_256 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_257 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_258 | **WARN** | funded ad ad_108 in scope_802 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_260 | **WARN** | unallocated $60 may change when pending outcome report outcome-report_2082 settles 2026-08-23 | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=1 |
| case_261 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_263 | **WARN** | unallocated $68 may change when pending outcome report outcome-report_2090 settles 2026-04-11 | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=1 |
| case_264 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_265 | **WARN** | funded ad ad_33 in scope_808 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_266 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_267 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_268 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_270 | **WARN** | funded ad ad_102 in scope_812 has unclear cta_audience_placement_fit evidence | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_272 | **WARN** | funded ad ad_11 in scope_463 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_273 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_274 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_275 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_276 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_277 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_281 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_282 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_283 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_285 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_287 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=4; metrics=4; funded=1; evidence_refs=27; pending=0 |
| case_288 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_289 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_290 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_291 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_293 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=28; pending=0 |
| case_294 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_295 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_296 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=14; pending=0 |
| case_297 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_298 | **WARN** | funded ad ad_34 in scope_477 has unclear cta_audience_placement_fit evidence; unallocated $75 may change when pending outcome report outcome-report_2152 settles 2026-05-16 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_299 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_300 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_302 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_303 | **WARN** | funded ad ad_33 in scope_1225 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=26; pending=0 |
| case_304 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_305 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_306 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_307 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_308 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_309 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_311 | **WARN** | unallocated $60 may change when pending outcome report outcome-report_2183 settles 2026-08-29 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_312 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_313 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_314 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_315 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_316 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=4; metrics=4; funded=1; evidence_refs=27; pending=0 |
| case_317 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_318 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_319 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=25; pending=0 |
| case_320 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_322 | **WARN** | funded ad ad_102 in scope_488 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_323 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_325 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_326 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_327 | **WARN** | unallocated $60 may change when pending outcome report outcome-report_2206 settles 2026-11-21 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_328 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_329 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_330 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_331 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_332 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_333 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_334 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_335 | **WARN** | funded ad ad_34 in scope_853 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=2; funded=1; evidence_refs=19; pending=0 |
| case_336 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_337 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_339 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_340 | **WARN** | funded ad ad_113 in scope_854 has unclear cta_audience_placement_fit evidence | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_342 | **WARN** | funded ad ad_101 in scope_860 has unclear cta_audience_placement_fit evidence | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_343 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_346 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_347 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_348 | **WARN** | funded ad ad_33 in scope_506 has unclear cta_audience_placement_fit evidence | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_349 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=19; pending=0 |
| case_350 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_351 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=38; pending=0 |
| case_352 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_353 | **WARN** | funded ad ad_108 in scope_868 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_354 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_355 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=26; pending=0 |
| case_358 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=19; pending=0 |
| case_359 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_360 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_361 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_362 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=38; pending=0 |
| case_364 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_365 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_366 | **WARN** | unallocated $73 may change when pending outcome report outcome-report_2291 settles 2026-03-16 | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_367 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_370 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_371 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_372 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_374 | **WARN** | funded ad ad_33 in scope_305 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_375 | **WARN** | funded ad ad_113 in scope_1415 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=2; funded=2; evidence_refs=19; pending=0 |
| case_376 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_377 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_378 | **WARN** | funded ad ad_175 in scope_215 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_379 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_380 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=19; pending=0 |
| case_382 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=19; pending=0 |
| case_383 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_384 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_385 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_386 | **WARN** | funded ad ad_108 in scope_1420 has unclear creative_market_matches_scope evidence | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_387 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_388 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_389 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=19; pending=0 |
| case_390 | **WARN** | unallocated $75 may change when pending outcome report outcome-report_2333 settles 2026-07-18 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_391 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_392 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_393 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_394 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=55; pending=0 |
| case_395 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_396 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_397 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_398 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_399 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_400 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=19; pending=0 |
| case_401 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_402 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_404 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_406 | **WARN** | funded ad ad_114 in scope_534 has unclear creative_market_matches_scope evidence; unallocated $73 may change when pending outcome report outcome-report_2350 settles 2026-02-08 | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_407 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_408 | **WARN** | funded ad ad_114 in scope_536 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_409 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_411 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_412 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=26; pending=0 |
| case_413 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_414 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_415 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_416 | **WARN** | funded ad ad_108 in scope_1430 has unclear creative_market_matches_scope evidence | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_417 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_418 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=17; pending=0 |
| case_419 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_421 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=16; pending=0 |
| case_422 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=16; pending=0 |
| case_423 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_424 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_425 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_426 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_427 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_429 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=19; pending=0 |
| case_430 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_431 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_432 | **WARN** | unallocated $68 may change when pending outcome report outcome-report_2411 settles 2026-12-12 | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_433 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=4; metrics=4; funded=1; evidence_refs=29; pending=0 |
| case_434 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=4; metrics=4; funded=1; evidence_refs=27; pending=0 |
| case_435 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_436 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=19; pending=0 |
| case_437 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_438 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_440 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_441 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_442 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=28; pending=0 |
| case_443 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_444 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_446 | **WARN** | funded ad ad_102 in scope_323 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_447 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_448 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_449 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=26; pending=0 |
| case_450 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_451 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_452 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_453 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_454 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_455 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_456 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_457 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=28; pending=0 |
| case_458 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_459 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=27; pending=0 |
| case_460 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_461 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_462 | **WARN** | funded ad ad_11 in scope_939 has unclear creative_market_matches_scope evidence | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_463 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_464 | **WARN** | funded ad ad_11 in scope_943 has unclear creative_market_matches_scope evidence | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_465 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=25; pending=0 |
| case_466 | **WARN** | funded ad ad_11 in scope_562 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_467 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_468 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_469 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_470 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_471 | **WARN** | funded ad ad_153 in scope_152 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_472 | **WARN** | funded ad ad_51 in scope_949 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_473 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_474 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_477 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_479 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_480 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_481 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_482 | **WARN** | funded ad ad_101 in scope_574 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_483 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_484 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=4; metrics=4; funded=1; evidence_refs=27; pending=0 |
| case_485 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_486 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_487 | **WARN** | unallocated $60 may change when pending outcome report outcome-report_2491 settles 2026-01-31 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_488 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_490 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_491 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_492 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_494 | **WARN** | funded ad ad_09 in scope_1318 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_495 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_497 | **WARN** | funded ad ad_113 in scope_581 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_498 | **WARN** | unallocated $73 may change when pending outcome report outcome-report_2514 settles 2026-12-20 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_499 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_500 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_501 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_502 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_503 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_505 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_507 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_510 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_512 | **WARN** | funded ad ad_11 in scope_980 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_513 | **WARN** | funded ad ad_102 in scope_1323 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=26; pending=0 |
| case_514 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_515 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_516 | **WARN** | funded ad ad_09 in scope_1325 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_517 | **WARN** | funded ad ad_33 in scope_1328 has unclear cta_audience_placement_fit evidence | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_518 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_519 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=4; metrics=4; funded=1; evidence_refs=27; pending=0 |
| case_520 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_521 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_522 | **WARN** | unallocated $63 may change when pending outcome report outcome-report_2570 settles 2026-09-27 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_523 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=2; evidence_refs=18; pending=0 |
| case_525 | **WARN** | funded ad ad_108 in scope_601 has unclear creative_market_matches_scope evidence; unallocated $70 may change when pending outcome report outcome-report_2575 settles 2026-10-25 | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_526 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_528 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_529 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_531 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_532 | **WARN** | funded ad ad_09 in scope_1441 has unclear creative_market_matches_scope evidence | scopes=1; metrics=2; funded=1; evidence_refs=14; pending=0 |
| case_533 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_534 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_535 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=16; pending=0 |
| case_536 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_537 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_538 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_539 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_541 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=28; pending=0 |
| case_542 | **WARN** | funded ad ad_108 in scope_606 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_543 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_544 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_545 | **WARN** | unallocated $65 may change when pending outcome report outcome-report_2601 settles 2026-10-19 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_546 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_547 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_548 | **WARN** | funded ad ad_113 in scope_609 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_550 | **WARN** | funded ad ad_145 in scope_131 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_551 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_552 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_553 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_554 | **WARN** | funded ad ad_114 in scope_617 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_555 | **WARN** | unallocated $70 may change when pending outcome report outcome-report_2639 settles 2026-09-18 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_556 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_557 | **WARN** | funded ad ad_51 in scope_1018 has unclear creative_market_matches_scope evidence | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_559 | **WARN** | funded ad ad_51 in scope_622 has unclear creative_market_matches_scope evidence; unallocated $63 may change when pending outcome report outcome-report_2651 settles 2026-12-20 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_561 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=1 |
| case_562 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_565 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=26; pending=0 |
| case_567 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_568 | **WARN** | funded ad ad_09 in scope_627 has unclear creative_market_matches_scope evidence | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_569 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=14; pending=0 |
| case_570 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=30; pending=0 |
| case_571 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_572 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_573 | **WARN** | funded ad ad_113 in scope_1340 has unclear cta_audience_placement_fit evidence | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_574 | **WARN** | funded ad ad_33 in scope_1027 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=2; funded=1; evidence_refs=19; pending=0 |
| case_575 | **WARN** | funded ad ad_34 in scope_1029 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_576 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_577 | **WARN** | funded ad ad_51 in scope_630 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_578 | **WARN** | funded ad ad_108 in scope_632 has unclear creative_market_matches_scope evidence | scopes=2; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_579 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_580 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_581 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=24; pending=0 |
| case_582 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=4; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_584 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_585 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_586 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_587 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_588 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_589 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_590 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=20; pending=0 |
| case_591 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_592 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_593 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_595 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=3; funded=1; evidence_refs=23; pending=0 |
| case_596 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=28; pending=0 |
| case_597 | **WARN** | funded ad ad_11 in scope_642 has unclear creative_market_matches_scope evidence; unallocated $63 may change when pending outcome report outcome-report_2720 settles 2026-12-20 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_598 | **WARN** | funded ad ad_33 in scope_303 has unclear cta_audience_placement_fit evidence | scopes=2; metrics=3; funded=2; evidence_refs=22; pending=0 |
| case_599 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_600 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_601 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_602 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_603 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_604 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_605 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_606 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=25; pending=0 |
| case_607 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=4; funded=1; evidence_refs=26; pending=0 |
| case_608 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_609 | **WARN** | unallocated $65 may change when pending outcome report outcome-report_2732 settles 2026-11-15 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_610 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=21; pending=0 |
| case_611 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=36; pending=0 |
| case_612 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_613 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_614 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=34; pending=0 |
| case_617 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_618 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_619 | **WARN** | unallocated $80 may change when pending outcome report outcome-report_2737 settles 2026-07-06 | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=1 |
| case_620 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=23; pending=0 |
| case_621 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_622 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_624 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=6; funded=1; evidence_refs=37; pending=0 |
| case_625 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=25; pending=0 |
| case_626 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=0 |
| case_627 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=37; pending=0 |
| case_628 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_629 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=2; funded=1; evidence_refs=18; pending=0 |
| case_631 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=2; evidence_refs=24; pending=0 |
| case_632 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_634 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_635 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=1; metrics=2; funded=1; evidence_refs=15; pending=0 |
| case_638 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=27; pending=0 |
| case_639 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=3; metrics=3; funded=1; evidence_refs=28; pending=0 |
| case_640 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_641 | **PASS** | Clean: no funded unclear consistency checks, decision-relevant pending reports, or thin-evidence funding. | scopes=2; metrics=3; funded=1; evidence_refs=22; pending=0 |
| case_642 | **WARN** | unallocated $140 may change when pending secondary report secondary-report_2494 settles 2026-10-26 | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=1 |
| case_643 | **WARN** | unallocated $140 may change when pending secondary report secondary-report_2497 settles 2026-10-26 | scopes=2; metrics=3; funded=0; evidence_refs=22; pending=1 |
