"""Validate Orchestrate's transcript and agent-trace ZIP deliverables."""
from __future__ import annotations
import argparse,zipfile
from pathlib import Path

def check(transcript:Path,trace:Path):
    with zipfile.ZipFile(transcript) as z:
        names=z.namelist()
        if names!=['log.txt']:raise ValueError(f'chat_transcript.zip must contain only root log.txt; found {names}')
        if z.testzip():raise ValueError('chat_transcript.zip failed integrity check')
        data=z.read('log.txt')
        if data.startswith(b'\xef\xbb\xbf'):raise ValueError('log.txt must not have a UTF-8 BOM')
        data.decode('utf-8')
    with zipfile.ZipFile(trace) as z:
        if not z.namelist():raise ValueError('agent-trace.zip is empty')
        if z.testzip():raise ValueError('agent-trace.zip failed integrity check')
    return {'transcript_entries':names,'trace_entries':len(zipfile.ZipFile(trace).namelist())}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('transcript',type=Path);p.add_argument('agent_trace',type=Path);a=p.parse_args();print(check(a.transcript,a.agent_trace))
