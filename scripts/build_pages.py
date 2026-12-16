"""Publish the static frontend from its source tree, without dependencies."""
import argparse
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def build(check=False):
    src=ROOT/'frontend'; dst=ROOT/'docs'
    expected={p.relative_to(src):p for p in src.rglob('*') if p.is_file()}
    if check:
        actual={p.relative_to(dst) for p in dst.rglob('*') if p.is_file()}
        if set(expected)!=actual or any((dst/k).read_bytes()!=v.read_bytes() for k,v in expected.items()):
            raise SystemExit('Pages output differs from frontend; run scripts/build_pages.py')
        return
    dst.mkdir(exist_ok=True)
    # Do not recursively delete unrelated files; fail on stale output instead.
    stale={p.relative_to(dst) for p in dst.rglob('*') if p.is_file()}-set(expected)
    if stale: raise SystemExit(f'remove stale Pages files explicitly: {sorted(map(str,stale))}')
    for rel,p in expected.items():
        target=dst/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');build(p.parse_args().check)
