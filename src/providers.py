"""Provider configuration helpers. Secrets are returned only to request code."""
from __future__ import annotations
import os

class ProviderConfigurationError(RuntimeError):
    pass

DEFAULT_MODELS={'gemini':'gemini-2.0-flash','openai':'gpt-4o-mini'}
KEY_ENV={'gemini':'GEMINI_API_KEY','openai':'OPENAI_API_KEY'}

def provider_chain()->list[tuple[str,str]]:
    primary=os.environ.get('LLM_PROVIDER','').strip().lower()
    if not primary:
        raise ProviderConfigurationError('LLM_PROVIDER is not set. Set it to gemini or openai, or pass --no-llm for an explicit deterministic run.')
    if primary not in DEFAULT_MODELS:
        raise ProviderConfigurationError('LLM_PROVIDER must be gemini or openai.')
    chain=[(primary,os.environ.get('LLM_MODEL','').strip())]
    for item in os.environ.get('LLM_FALLBACKS','').split(','):
        provider,sep,model=item.strip().partition(':')
        provider=provider.strip().lower()
        if provider in DEFAULT_MODELS:
            chain.append((provider,model.strip() if sep else ''))
    if len(chain)==1:
        fallback=os.environ.get('LLM_FALLBACK_PROVIDER','').strip().lower()
        if fallback in DEFAULT_MODELS:
            chain.append((fallback,os.environ.get('LLM_FALLBACK_MODEL','').strip()))
    result=[];seen=set()
    for provider,model in chain:
        model=model or DEFAULT_MODELS[provider]
        if (provider,model) not in seen:
            result.append((provider,model));seen.add((provider,model))
    return result

def api_key(provider:str)->str|None:
    return os.environ.get(KEY_ENV[provider])

def validate_primary_key()->tuple[str,str]:
    provider,model=provider_chain()[0]
    if not api_key(provider):
        raise ProviderConfigurationError(f"LLM_PROVIDER={provider} but {KEY_ENV[provider]} is not set. Configure that environment variable before running, or pass --no-llm for a deterministic run.")
    return provider,model
