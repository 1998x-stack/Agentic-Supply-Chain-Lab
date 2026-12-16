"""Paired optimization benchmark on the unchanged Beer Game simulator."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean, pvariance
import scipy
from asc_lab.environments.beer_game import Config
from asc_lab.policies.inventory import AdaptiveConfig
from asc_lab.benchmarks.inventory import demand_path, run
from asc_lab.planning.optimization import oracle, mpc

METHODS=('fixed','demand_match','v03_selected','local_mpc','central_mpc','central_mpc_long','oracle_milp')
SCENARIOS=('steady','step','iid','trend','bursts')

def metrics(trace, cap):
    retail=trace[::4];factory=trace[3::4];d=[r['demand'] for r in retail];v=pvariance(d)
    return dict(cost=sum(r['cost'] for r in trace),fill=sum(r['immediate_fill'] for r in retail)/sum(d) if sum(d) else None,bullwhip=pvariance([r['order'] for r in factory])/v if v else None,terminal_stock=sum(r['stock'] for r in trace[-4:]),terminal_backlog=sum(r['backlog'] for r in trace[-4:]),terminal_outstanding=sum(r['outstanding'] for r in trace[-4:]),cap_violations=sum(r['order']>cap for r in trace))

def benchmark(output, weeks=25, seeds=3, horizon=6, cap=60, time_limit=10):
    if weeks<2 or seeds<1 or horizon<1:raise ValueError('invalid experiment size')
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    c=Config();rows=[];trace_rows=[]
    for s in SCENARIOS:
        for seed in ([200] if s in ('steady','step') else range(200,200+seeds)):
            demand=demand_path(s,weeks,seed)
            lp,ip,orows=oracle(demand,c,cap=cap,time_limit=time_limit)
            for method in METHODS:
                solves=[]
                if method=='oracle_milp':trace=orows;solves=[ip]
                elif method in ('local_mpc','central_mpc','central_mpc_long'):
                    trace,solves=mpc(demand,c,centralized=method!='local_mpc',horizon=2*horizon if method=='central_mpc_long' else horizon,cap=cap,time_limit=time_limit)
                else:
                    spec=AdaptiveConfig(method='ses',alpha=.1,gain=.25,z=1) if method=='v03_selected' else method
                    _,trace=run(spec,demand,c,include_trace=True)
                m=metrics(trace,cap)
                if not m['cap_violations'] and m['cost']+1e-5<max(lp.objective,ip.lower_bound):raise RuntimeError('feasible policy below certified bound')
                if not m['cap_violations'] and ip.optimal and m['cost']+1e-5<ip.objective:raise RuntimeError('feasible policy beats exact optimum')
                meta=dict(scenario=s,seed=seed,policy=method)
                rows.append(dict(**meta,**m,lp_bound=lp.objective,milp_bound=ip.lower_bound,oracle_cost=ip.objective,oracle_optimal=ip.optimal,oracle_gap=ip.gap,solver_calls=len(solves),nonoptimal_solves=sum(not p.optimal for p in solves),max_solver_gap=max((p.gap for p in solves),default=0.)))
                trace_rows.extend(dict(**meta,**{k:r[k] for k in ('week','role','demand','received','shipped','immediate_fill','stock','backlog','outstanding','order','cost')}) for r in trace)
            print(s,seed,'oracle',ip.objective,'optimal',ip.optimal,flush=True)
    def write(name,rs):
        with (output/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
    write('episodes.csv',rows);write('trace.csv',trace_rows)
    lines=['# V0.4 optimization benchmark','',f'{weeks} weeks; {seeds} seeds per stochastic scenario (starting at 200); horizons {horizon} and {2*horizon} (central long); cap {cap}; alpha 0.3; {time_limit}s solver limit per solve; SciPy {scipy.__version__}.','',f'{len(rows)} policy episodes, {len(trace_rows)} node-week records. {sum(r["nonoptimal_solves"] for r in rows)} nonoptimal accepted MILP solves. {sum(r["cap_violations"] for r in rows)} baseline cap violations.','', '| Scenario | Policy | Cost | Immediate fill | Bullwhip | Terminal stock | Terminal backlog | LP bound | Oracle cost |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
    summary=[]
    for s in SCENARIOS:
        for method in METHODS:
            rs=[r for r in rows if r['scenario']==s and r['policy']==method]
            avg=lambda key:mean(r[key] for r in rs if r[key] is not None) if any(r[key] is not None for r in rs) else None
            a=dict(scenario=s,policy=method,n=len(rs),**{k:avg(k) for k in ('cost','fill','bullwhip','terminal_stock','terminal_backlog','terminal_outstanding','lp_bound','oracle_cost')})
            summary.append(a);bw='N/A' if a['bullwhip'] is None else f'{a["bullwhip"]:.3f}'
            lines.append(f'| {s} | {method} | {a["cost"]:.2f} | {a["fill"]:.2%} | {bw} | {a["terminal_stock"]:.2f} | {a["terminal_backlog"]:.2f} | {a["lp_bound"]:.2f} | {a["oracle_cost"]:.2f} |')
    write('summary.csv',summary)
    lines+=['','Oracle LP is a relaxation (not executable). Oracle MILP is a replay-verified incumbent; only if optimal is it the exact cap-constrained optimum. MPC knows the current week and episode length but not future realized demand. Local MPC approximates unsent outstanding goods with nominal arrival timing. Local and short central MPC use the same horizon and forecast rule; long central MPC doubles the horizon without changing other settings. The information sets and prediction models differ, so their gap is not a pure causal estimate of coordination. No terminal cost or fill constraint; cost-only solutions can sacrifice service. Small synthetic sample; no broad statistical claims.']
    (output/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (output/'manifest.json').write_text(json.dumps(dict(weeks=weeks,seeds=list(range(200,200+seeds)),deterministic_seed=200,horizon=horizon,long_horizon=2*horizon,cap=cap,alpha=.3,time_limit=time_limit,scipy=scipy.__version__,episodes=len(rows),node_weeks=len(trace_rows),solver_calls=sum(r['solver_calls'] for r in rows)+len(rows)//len(METHODS),nonoptimal_solves=sum(r['nonoptimal_solves'] for r in rows),cap_violations=sum(r['cap_violations'] for r in rows)),indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',default='results/optimization');p.add_argument('--weeks',type=int,default=25);p.add_argument('--seeds',type=int,default=3);p.add_argument('--horizon',type=int,default=6);p.add_argument('--cap',type=int,default=60);p.add_argument('--time-limit',type=float,default=10)
    a=p.parse_args();benchmark(a.output,a.weeks,a.seeds,a.horizon,a.cap,a.time_limit)
