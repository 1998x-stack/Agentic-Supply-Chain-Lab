"""Paired V0.5 stress evaluation and reproducible reports."""
import argparse,csv,json
from pathlib import Path
from statistics import mean
from asc_lab.environments.stress import PROFILES,METHODS,scenario,run,cvar

def benchmark(out,weeks=30,seeds=8,horizon=10,samples=6):
    if weeks<14 or seeds<2 or horizon<1 or samples<2:raise ValueError('invalid experiment')
    out=Path(out);out.mkdir(parents=True,exist_ok=True);rows=[];traces=[]
    for profile in PROFILES:
        for seed in range(300,300+seeds):
            demands,shocks=scenario(profile,weeks,seed)
            for method in METHODS:
                m,trace,choices=run(method,profile,demands,shocks,seed,horizon=horizon,samples=samples)
                meta=dict(profile=profile,seed=seed,policy=method);rows.append(dict(**meta,**m))
                traces.extend(dict(**meta,mode=choices[i//4],**r) for i,r in enumerate(trace))
        print(profile,'complete',flush=True)
    summary=[]
    for profile in PROFILES:
        for method in METHODS:
            rs=[r for r in rows if r['profile']==profile and r['policy']==method];cost=[r['cost'] for r in rs]
            recovered=[r['recovery_weeks'] for r in rs if r['recovery_censored'] is False]
            applicable=[r for r in rs if r['recovery_censored'] is not None]
            summary.append(dict(profile=profile,policy=method,n=len(rs),cost=mean(cost),cvar75=cvar(cost),fill=mean(r['fill'] for r in rs),service_pass=mean(r['fill']>=.95 for r in rs),terminal_backlog=mean(r['terminal_backlog'] for r in rs),recovered=len(recovered),recovery_applicable=len(applicable),mean_recovery=mean(recovered) if recovered else None,service_fallbacks=sum(r['service_fallbacks'] for r in rs)))
    for name,rs in [('episodes.csv',rows),('summary.csv',summary),('trace.csv',traces)]:
        with (out/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
    manifest=dict(weeks=weeks,seeds=list(range(300,300+seeds)),horizon=horizon,samples=samples,episodes=len(rows),node_weeks=len(traces),outage_weeks=[8,9,10,11],planner_beta=.75,service_target=.95)
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    lines=['# V0.5 stress benchmark','',f'{len(rows)} episodes; {len(traces)} node-week records; {weeks} weeks; seeds 300–{299+seeds}; {samples} scenarios per candidate, {horizon}-week lookahead.','', '| Profile | Policy | Mean cost | CVaR75 | Fill | Episodes ≥95% | Terminal backlog | Recovered | Fallbacks |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in summary:
        lines.append(f'| {r["profile"]} | {r["policy"]} | {r["cost"]:.2f} | {r["cvar75"]:.2f} | {r["fill"]:.2%} | {r["service_pass"]:.2%} | {r["terminal_backlog"]:.2f} | {r["recovered"]}/{r["recovery_applicable"]} | {r["service_fallbacks"]} |')
    lines+=['','CVaR75 is empirical mean of the worst 25% of realized episode costs (fractional quantile mass). Fill is mean episode immediate retail fill. Recovery is confirmation of three consecutive weeks with weekly fill >=95% after the last outage week; unrecovered episodes are right-censored. The 95% sampled mean service filter is not a guarantee; fallbacks maximize sampled mean fill first. Small synthetic sample, not a real-world estimate.']
    (out/'report.md').write_text('\n'.join(lines)+'\n')
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='results/stress');p.add_argument('--weeks',type=int,default=30);p.add_argument('--seeds',type=int,default=8);p.add_argument('--horizon',type=int,default=10);p.add_argument('--samples',type=int,default=6);a=p.parse_args();print(benchmark(a.output,a.weeks,a.seeds,a.horizon,a.samples))
