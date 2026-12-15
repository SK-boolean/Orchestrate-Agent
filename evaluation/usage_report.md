# Usage report

- Run ID: 78dcacdbbee446ff86f3b5ca167ec512
- Requests: 500
- Provider calls/attempts: 990 (554 successful; 436 failed attempts)
- Verification-rejected responses: 57 (the underlying provider attempt is counted when it occurred in this run; cache-only rejection does not imply a new call)
- Cache hits: 48
- Cache misses: 0
- Fallback attempts/calls: 108
- Fallback cases: 102
- Models used: gemini/gemini-3.1-flash-lite, gemini/gemini-3.5-flash-lite
- Input tokens from successful provider calls: 1239618
- Output tokens from successful provider calls: 186775
- Total tokens: 1426393
- Average tokens per request: 2852.79
- Estimated total cost: $0.788412
- Estimated cost per request: $0.00157682

## Prices used
- gemini/gemini-3.1-flash-lite: input $0.25/million, output $1.5/million; 108 attempts, 240249 input and 38398 output tokens; estimated cost $0.117659. Source: Google Gemini API pricing, Standard paid tier; date: 2026-12-13.
- gemini/gemini-3.5-flash-lite: input $0.3/million, output $2.5/million; 882 attempts, 999369 input and 148377 output tokens; estimated cost $0.670753. Source: Google Gemini API pricing, Standard paid tier; date: 2026-12-13.

## Per-call records
- text: gemini/gemini-3.1-flash-lite, status http_error: 1 records; 0 input and 0 output tokens.
- text: gemini/gemini-3.1-flash-lite, status success: 97 records; 229090 input and 37148 output tokens.
- text: gemini/gemini-3.1-flash-lite, status verification_rejected: 28 records; 0 input and 0 output tokens.
- text: gemini/gemini-3.5-flash-lite, status error: 1 records; 0 input and 0 output tokens.
- text: gemini/gemini-3.5-flash-lite, status http_error: 392 records; 0 input and 0 output tokens.
- text: gemini/gemini-3.5-flash-lite, status success: 403 records; 950106 input and 143727 output tokens.
- text: gemini/gemini-3.5-flash-lite, status verification_rejected: 29 records; 0 input and 0 output tokens.
- vision: gemini/gemini-3.1-flash-lite, status cache_hit: 10 records; 0 input and 0 output tokens.
- vision: gemini/gemini-3.1-flash-lite, status success: 10 records; 11159 input and 1250 output tokens.
- vision: gemini/gemini-3.5-flash-lite, status cache_hit: 38 records; 0 input and 0 output tokens.
- vision: gemini/gemini-3.5-flash-lite, status http_error: 42 records; 0 input and 0 output tokens.
- vision: gemini/gemini-3.5-flash-lite, status success: 44 records; 49263 input and 4650 output tokens.

Failed provider attempts stop the run after retry/fallback policy is exhausted. Re-running the same command resumes the incomplete run from successful per-case caches. Deterministic wording is used only with explicit --no-llm, or after a visible verifier-rejection record.
