"""Transparent local model pricing configuration and cost estimation."""
from __future__ import annotations
import json
from pathlib import Path

class PricingConfigurationError(RuntimeError):
    pass

def load_pricing(path: Path) -> dict:
    try:
        data=json.loads(path.read_text(encoding='utf-8'))
    except (OSError,ValueError) as exc:
        raise PricingConfigurationError(f"Cannot read model pricing configuration {path}: {exc}") from exc
    if not isinstance(data.get('models'),dict):
        raise PricingConfigurationError(f"Pricing configuration {path} must contain a models object")
    return data

def estimate_cost(records:list[dict], pricing:dict) -> tuple[float|None,dict,str|None]:
    calls=[r for r in records if r.get('status') in ('success','http_error','error')]
    by={}; missing=[]; unpriced=[]; total=0.0
    for r in calls:
        provider,model=r.get('provider'),r.get('model')
        if not provider or not model: continue
        name=f'{provider}/{model}'; slot=by.setdefault(name,{'input_tokens':0,'output_tokens':0,'input_price':None,'output_price':None,'cost':0.0,'attempts':0})
        slot['attempts']+=1; slot['input_tokens']+=int(r.get('input_tokens') or 0); slot['output_tokens']+=int(r.get('output_tokens') or 0)
    for name,slot in by.items():
        entry=pricing['models'].get(name)
        if entry is None:
            missing.append(name); continue
        slot['input_price']=entry.get('input_usd_per_million_tokens'); slot['output_price']=entry.get('output_usd_per_million_tokens')
        if slot['input_price'] is None or slot['output_price'] is None:
            unpriced.append(name); continue
        slot['cost']=(slot['input_tokens']*float(slot['input_price'])+slot['output_tokens']*float(slot['output_price']))/1_000_000
        total+=slot['cost']
    if missing: raise PricingConfigurationError('Missing pricing.json model entries for used model(s): '+', '.join(sorted(missing)))
    return (None if unpriced else total),by,(', '.join(sorted(unpriced)) if unpriced else None)

def require_model_entries(models:list[tuple[str,str]], pricing:dict) -> None:
    absent=sorted({f'{provider}/{model}' for provider,model in models if f'{provider}/{model}' not in pricing['models']})
    if absent:
        raise PricingConfigurationError('Missing pricing.json model entries for configured model(s): '+', '.join(absent))
