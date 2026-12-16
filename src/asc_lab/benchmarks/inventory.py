"""Paired development/holdout sensitivity benchmark, standard library only."""
import argparse
import csv
import json
from dataclasses import asdict
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean, pvariance, stdev
from math import sqrt
from asc_lab.environments.beer_game import BeerGame, Config
from asc_lab.policies.inventory import AdaptiveConfig, make_policies

SCENARIOS = ('iid', 'trend', 'bursts')
BASELINES = {'fixed':'fixed', 'demand_match':'demand_match', 'base_stock':'base_stock', 'reactive':'reactive'}
DEFAULTS = {'ma4':AdaptiveConfig(), 'ses03':AdaptiveConfig(method='ses'), 'ma4_damped':AdaptiveConfig(gain=.5), 'ses03_safety':AdaptiveConfig(method='ses', z=1)}

def demand_path(scenario, weeks, seed):
    rng = Random(seed)
    if scenario == 'steady': return [4]*weeks
    if scenario == 'step': return [4 if t<4 else 8 for t in range(weeks)]
    if scenario == 'iid': return [rng.randint(2,10) for _ in range(weeks)]
    if scenario == 'trend': return [max(0, 4+t//8+rng.randint(-2,2)) for t in range(weeks)]
    if scenario == 'bursts': return [rng.randint(3,5)+(8 if t%13 in (6,7,8) else 0) for t in range(weeks)]
    raise ValueError('unknown scenario')

def run(spec, demands, config=Config(), include_trace=False):
    env=BeerGame(config)
    policies=make_policies(spec, config)
    trace=[]
    for d in demands:
        rows=env.step(d, policies)
        if include_trace:
            for row,p in zip(rows,policies):
                if hasattr(p,'last'): row.update(p.last)
        trace.extend(rows)
    if not trace: raise ValueError('empty episode')
    retail=trace[::4]; factory=trace[3::4]; total=sum(r['demand'] for r in retail)
    var=pvariance([r['demand'] for r in retail])
    result=dict(cost=sum(r['cost'] for r in trace), fill=sum(r['immediate_fill'] for r in retail)/total if total else None, bullwhip=pvariance([r['order'] for r in factory])/var if var else None, terminal_backlog=sum(env.backlog), terminal_stock=sum(env.stock), terminal_outstanding=sum(env.outstanding))
    return (result,trace) if include_trace else result

def candidates():
    for method,settings in [('ma',(2,4,8)),('ses',(.1,.3,.7))]:
        for setting,gain,z in product(settings,(.25,.5,1.),(0.,1.,2.)):
            kw={'window':setting} if method=='ma' else {'alpha':setting}
            yield f'{method}_{setting}_g{gain}_z{z}',AdaptiveConfig(method=method,gain=gain,z=z,**kw)

def average(rows, key):
    v=[r[key] for r in rows if r[key] is not None]
    return mean(v) if v else None

def write_csv(path, rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def evaluate(out, weeks=52, dev_n=10, hold_n=30):
    if weeks<10 or not 2<=dev_n<=80 or not 2<=hold_n<=100: raise ValueError('invalid experiment size')
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    dev=range(10,10+dev_n); hold=range(100,100+hold_n)
    grid=dict(candidates()); sensitivity=[]
    for name,spec in grid.items():
        rows=[run(spec,demand_path(s,weeks,k)) for s in SCENARIOS for k in dev]
        sensitivity.append(dict(policy=name,**asdict(spec),cost=average(rows,'cost'),fill=average(rows,'fill'),bullwhip=average(rows,'bullwhip'),terminal_backlog=average(rows,'terminal_backlog')))
    feasible=[r for r in sensitivity if r['fill']>=.95]
    winner=min(feasible,key=lambda r:(r['cost'],r['policy'])) if feasible else None
    selected={**BASELINES,**DEFAULTS}
    if winner: selected['dev_selected']=grid[winner['policy']]
    episodes=[]
    for scenario in ('steady','step',*SCENARIOS):
        for k in ([100] if scenario in ('steady','step') else hold):
            path=demand_path(scenario,weeks,k)
            for name,spec in selected.items():
                episodes.append(dict(scenario=scenario,seed=k,policy=name,**run(spec,path)))
    summary=[]
    for s in ('steady','step',*SCENARIOS):
        ref={r['seed']:r['cost'] for r in episodes if r['scenario']==s and r['policy']=='demand_match'}
        for name in selected:
            rs=[r for r in episodes if r['scenario']==s and r['policy']==name];diff=[r['cost']-ref[r['seed']] for r in rs]
            delta=mean(diff); margin=1.96*stdev(diff)/sqrt(len(diff)) if len(diff)>1 else None
            summary.append(dict(scenario=s,policy=name,n=len(rs),cost=average(rs,'cost'),fill=average(rs,'fill'),bullwhip=average(rs,'bullwhip'),terminal_backlog=average(rs,'terminal_backlog'),terminal_stock=average(rs,'terminal_stock'),terminal_outstanding=average(rs,'terminal_outstanding'),paired_delta=delta,ci_low=delta-margin if margin is not None else None,ci_high=delta+margin if margin is not None else None))
    write_csv(out/'sensitivity.csv',sensitivity);write_csv(out/'episodes.csv',episodes);write_csv(out/'summary.csv',summary)
    manifest=dict(weeks=weeks,development_seeds=list(dev),holdout_seeds=list(hold),scenarios=list(SCENARIOS),grid_size=len(grid),development_episodes=len(grid)*len(dev)*len(SCENARIOS),holdout_episodes=len(episodes),selection='minimum development mean cost among mean episode fill >= .95',selected=winner['policy'] if winner else None,feasible_candidates=len(feasible),config=asdict(Config()),policies={k:v if isinstance(v,str) else asdict(v) for k,v in selected.items()})
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    lines=['# V0.3 inventory strategy experiment','',f'Weeks: {weeks}. Development runs: {manifest["development_episodes"]}; evaluation runs (including deterministic checks): {len(episodes)}. Feasible development candidates: {len(feasible)}/{len(grid)}. Selected: {manifest["selected"] or "none"}.','', '| Scenario | Policy | Cost | Fill | Bullwhip | Terminal backlog | Paired cost delta | Approx. 95% interval |','|---|---|---:|---:|---:|---:|---:|---|']
    for r in summary:
        bw='N/A' if r['bullwhip'] is None else f'{r["bullwhip"]:.3f}'
        ci='N/A' if r['ci_low'] is None else f'[{r["ci_low"]:.1f}, {r["ci_high"]:.1f}]'
        lines.append(f'| {r["scenario"]} | {r["policy"]} | {r["cost"]:.2f} | {r["fill"]:.2%} | {bw} | {r["terminal_backlog"]:.2f} | {r["paired_delta"]:.2f} | {ci} |')
    lines+=['','Paired delta is policy minus demand_match; negative means lower cost. Intervals are descriptive normal approximations across paired seeds, unadjusted for multiple comparisons. Deterministic scenarios have one episode. Selection uses development seeds only, pooled mean episode fill (not a per-scenario guarantee). Fixed safety buffer is 12 units; sensitivity varies forecast, gain and residual-based safety multiplier, not buffer. No real data, terminal penalties, procurement cost or variable lead times; no claim of optimality.']
    (out/'report.md').write_text('\n'.join(lines)+'\n')
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',default='results/inventory');p.add_argument('--weeks',type=int,default=52);p.add_argument('--dev-n',type=int,default=10);p.add_argument('--hold-n',type=int,default=30)
    a=p.parse_args();print(json.dumps(evaluate(a.output,a.weeks,a.dev_n,a.hold_n),indent=2))
