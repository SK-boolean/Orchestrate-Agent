"""Help stage sanitized exported agent traces after the session is closed.

This helper intentionally does not discover or export live chat sessions.
Provide explicit export files, review the staged copies, then archive them.
"""
from __future__ import annotations
import argparse,re,shutil
from pathlib import Path

SECRET=re.compile(r'(?i)(api[_-]?key|authorization|bearer|password|secret|cookie|token)(["\'=: ]+)(?:bearer\s+)?([^\s,;"\']{6,})')
TOKEN_PATTERNS=[
    re.compile(r'(?i)\bsk-[A-Za-z0-9_-]{20,}\b'),
    re.compile(r'(?<![A-Za-z0-9_-])AIza[0-9A-Za-z_-]{35}(?![A-Za-z0-9_-])'),
    re.compile(r'\bAQ\.[A-Za-z0-9_-]{24,}\b'),
    re.compile(r'\bgh[pousr]_[A-Za-z0-9_]{20,}\b'),
    re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{20,}\b'),
]
SKIP={'auth.json','config.toml','.env','.env.local'}

def redact(text:str):
    text=SECRET.sub(lambda m:m.group(1)+m.group(2)+'[REDACTED]',text)
    for pattern in TOKEN_PATTERNS:text=pattern.sub('[REDACTED_TOKEN]',text)
    return text

def redaction_count(text:str):
    count=len(SECRET.findall(text))
    return count+sum(len(p.findall(text)) for p in TOKEN_PATTERNS)

def main():
    p=argparse.ArgumentParser(description='Stage explicit Codex rollout and Claude planning exports after closing the session.')
    p.add_argument('--codex-export',type=Path,required=True);p.add_argument('--claude-export',type=Path,required=True);p.add_argument('--stage-dir',type=Path,default=Path('trace_staging'));p.add_argument('--repo-root',type=Path,default=Path.cwd())
    a=p.parse_args(); stage=a.stage_dir.resolve(); root=a.repo_root.resolve(); stage.mkdir(parents=True,exist_ok=True); copied=[]; redactions=0
    for label,source in [('codex',a.codex_export),('claude',a.claude_export)]:
        if not source.is_file():raise FileNotFoundError(source)
        if source.name in SKIP or source.suffix.lower() in {'.toml','.env'}:raise ValueError(f'refusing auth/config export: {source.name}')
        raw=source.read_text(encoding='utf-8',errors='replace'); clean=redact(raw); redactions+=redaction_count(raw); target=stage/f'{label}_{source.name}'
        target.write_text(clean,encoding='utf-8',newline='\n');copied.append(target.name)
    log=root/'log.txt'
    with log.open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Trace staging\n');f.write('Staged files: '+', '.join(copied)+'\n');f.write(f'Redactions applied: {redactions}\n');f.write('Excluded authentication/config files and unrelated sessions; review staged copies before archiving.\n')
    print({'stage_dir':str(stage),'files':copied,'redactions':redactions})

if __name__=='__main__':main()
