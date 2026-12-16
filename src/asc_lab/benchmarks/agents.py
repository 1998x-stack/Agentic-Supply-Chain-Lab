"""A1 offline integration benchmark; not a live LLM performance evaluation."""
import argparse
import json
from pathlib import Path
from statistics import mean
from asc_lab.agents.adapters import DeterministicAdapter
from asc_lab.agents.runtime import run_episode, replay
from asc_lab.benchmarks.unified import Case, run_case
from asc_lab.environments.stress import PROFILES, scenario

MODES = ('direct', 'tool', 'invalid', 'error', 'loop')


def benchmark(output, weeks=14, seeds=3):
    if not 14 <= weeks <= 52 or not 1 <= seeds <= 20:
        raise ValueError('invalid experiment size')
    out = Path(output); out.mkdir(parents=True, exist_ok=True)
    episodes = []
    with (out/'decisions.jsonl').open('w', encoding='utf-8') as f:
        for profile in PROFILES:
            for seed in range(500,500+seeds):
                d,s = scenario(profile,weeks,seed)
                case = Case(profile,seed,tuple(d),tuple(s))
                base, trace = run_case(case,'demand_match')
                for mode in MODES:
                    record = run_episode(case,lambda role: DeterministicAdapter(mode))
                    replay(case,record)
                    if record['trace'] != [{k:v for k,v in r.items() if k!='mode'} for r in trace]:
                        raise RuntimeError('stub/fallback baseline parity failed')
                    episodes.append(dict(profile=profile,seed=seed,mode=mode,**record['metrics']))
                    f.write(json.dumps(record,allow_nan=False)+'\n')
    summary = []
    for mode in MODES:
        rs = [r for r in episodes if r['mode']==mode]
        summary.append(dict(mode=mode,episodes=len(rs),decisions=len(rs)*weeks*4,
                            fallbacks=sum(r['fallbacks'] for r in rs),model_calls=sum(r['model_calls'] for r in rs),
                            tool_calls=sum(r['tool_calls'] for r in rs),mean_cost=mean(r['cost'] for r in rs),
                            mean_fill=mean(r['fill'] for r in rs)))
    report = dict(stage='A1',adapter='deterministic stubs only',weeks=weeks,seeds=list(range(500,500+seeds)),
                  cases=len(PROFILES)*seeds,episodes=len(episodes),decisions=len(episodes)*weeks*4,
                  replay_passed=len(episodes),baseline_parity=len(episodes),summary=summary)
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='results/agents');p.add_argument('--weeks',type=int,default=14);p.add_argument('--seeds',type=int,default=3)
    a=p.parse_args();print(json.dumps(benchmark(a.output,a.weeks,a.seeds),indent=2))
