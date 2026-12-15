# Orchestrate decision agent

## Reproduce the CSV

From the repository root, run `python main.py`. The entry point resolves its output location from the script path, so `output.csv` is written at the repository root even when invoked with an absolute script path from another directory. With no flags, this is real provider mode and enables vision. Startup prints the active mode, model and vision cap. `--cache-only` and `--no-llm` are explicit provider-free opt-ins; cache-only never reads provider/key environment settings or makes model/vision calls. Use `--fresh` to move existing text and vision caches to `evaluation/cache_archive/` and start a new run ID. The usage report then covers calls made for that new run's CSV.

## Models and verification

The real run reads `LLM_PROVIDER`, `LLM_MODEL`, `LLM_FALLBACKS` and credentials from the process environment. Both Gemini and OpenAI are supported; configure a fallback with values such as `LLM_FALLBACKS=openai:gpt-4o-mini`. Missing primary credentials stop the run clearly. Each case gets a cached text response; transient errors retry with exponential backoff, then may use the configured fallback. Provider exhaustion stops the run, and rerunning resumes successful responses from cache. The previous full run used Gemini and resumed from cache. Setup/trial calls appear in `evaluation/usage.jsonl` and the usage report.

Proposed-test structure and budget/allocation fields are deterministic and protected from model edits. Quoted numbers are checked against case evidence. Rejected responses are logged as `verification_rejected`; a rejected cached response is refreshed during real mode. `pricing.json` contains per-million-token input/output rates by model, source notes and source dates. Fill in current rates and dates there. Missing model entries fail clearly; unset prices leave cost unavailable rather than zero. The report gives total estimated cost, cost/request, per-model totals and prices used.

## Vision

Local media is inspected only when a request asks for visual evidence. Images cite a filename and visible detail; videos use `ffprobe`/`ffmpeg` and cite offsets from the original timeline. `config.json` sets the default hard cap to 100 calls, enough for all 59 known candidates. `VISION_MAX_CALLS` overrides the config. Cached descriptions are free. Cache-only mode disables new vision calls while permitting cache reuse.

## Outputs

The run writes `output.csv`, case traces, `evaluation/evaluation.md` and `evaluation/usage_report.md`. The CSV has the required eight columns and one row per request. Install dependencies with `pip install -r requirements.txt` (Python 3.11+ recommended).

