"""Build and verify the code.zip required for submission."""
from __future__ import annotations
import argparse, os, shutil, tempfile, zipfile
from datetime import datetime
from pathlib import Path

EXCLUDED_DIRS={'__pycache__','.pytest_cache','.pytest-tmp','.mypy_cache','.ruff_cache','.venv','venv','node_modules','llm_cache','media_cache','vision_cache','cache_archive'}
EXCLUDED_NAMES={'output.csv','Datasets.zip','code.zip','run_state.json','mock_run.py','mock_run_report.md','mock_usage_report.md'}
EXCLUDED_SUFFIXES={'.pyc','.pyo','.env','.sqlite','.db','.mp4','.jpg','.jpeg','.png','.webp'}

def build(root:Path)->Path:
    code=root/'code'; dest=root/'code.zip'
    if dest.exists():
        stamp=datetime.now().strftime('%Y%m%d-%H%M%S')
        prior=root/f'code.zip.previous-{stamp}'
        shutil.move(str(dest),str(prior))
    files=[]
    for path in sorted(code.rglob('*')):
        rel=path.relative_to(code)
        if not path.is_file() or any(part in EXCLUDED_DIRS for part in rel.parts):continue
        if path.name in EXCLUDED_NAMES or path.suffix.lower() in EXCLUDED_SUFFIXES:continue
        if path.name.startswith('.env') and path.name!='.env.example':continue
        files.append((path,rel.as_posix()))
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as archive:
        for path,name in files:archive.write(path,name)
    required={'main.py','README.md','requirements.txt','.env.example','evaluation/evaluation.md','evaluation/usage_report.md'}
    with zipfile.ZipFile(dest) as archive:
        names=set(archive.namelist())
        if len(names)!=len(archive.namelist()):raise RuntimeError('package contains duplicate archive paths')
        missing=required-names
        if missing:raise RuntimeError(f'package missing required files: {sorted(missing)}')
        forbidden={'run_state.json','mock_run.py','mock_run_report.md','mock_usage_report.md'}
        if any(Path(n).name in forbidden or 'evaluation/vision_cache/' in n or n.startswith('evaluation/vision_cache/') for n in names):
            raise RuntimeError('package contains a run cache/state or mock-only artifact')
        if archive.testzip():raise RuntimeError('package ZIP integrity check failed')
        if any(n.startswith(('dataset/','Datasets/')) or n.endswith(('.env','.sqlite','.db','.mp4','.jpg')) for n in names):
            raise RuntimeError('package contains excluded input, credential, or media files')
        with tempfile.TemporaryDirectory(prefix='orchestrate-package-verify-') as temp:
            archive.extractall(temp)
            for name in required:
                if not (Path(temp)/name).is_file():raise RuntimeError(f'extracted package missing {name}')
    print('code.zip contents:')
    for _,name in files:print(name)
    print(f'Verified {len(files)} files in {dest.name}; required entrypoints/docs extracted successfully.')
    return dest

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path.cwd());args=parser.parse_args();build(args.root.resolve())
