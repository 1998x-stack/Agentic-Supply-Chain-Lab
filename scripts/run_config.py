"""Execute a versioned benchmark configuration."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from asc_lab.benchmarks.unified import benchmark

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('config',type=Path);p.add_argument('--output',default='results/v1')
    a=p.parse_args();c=json.loads(a.config.read_text())
    if not isinstance(c,dict) or set(c)!={'weeks','seeds','horizon','samples','include_mpc'}:
        p.error('invalid configuration fields')
    if any(type(c[k]) is not int for k in ('weeks','seeds','horizon','samples')) or type(c['include_mpc']) is not bool:
        p.error('invalid configuration types')
    print(benchmark(a.output,**c)['manifest'])
