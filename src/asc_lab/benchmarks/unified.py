"""Unified paired benchmark; preserves historical simulator semantics."""
import argparse,csv,hashlib,json
from copy import deepcopy
from dataclasses import asdict,dataclass
from pathlib import Path
from random import Random
from statistics import mean
from asc_lab.environments.beer_game import BeerGame,Config
from asc_lab.policies.inventory import AdaptiveConfig,make_policies
from asc_lab.environments.stress import StressGame,Shock,PROFILES,MODES,scenario,draw_shock,mode_policies,measure,cvar,recovery
METHODS=('fixed','demand_match','v03_selected','reserve16','mean','mean_service','cvar','cvar_service','worst','central_mpc12')
FACTORIAL=('mean','mean_service','cvar','cvar_service')
@dataclass(frozen=True)
class Case:
    profile:str
    seed:int
    demand:tuple
    shocks:tuple
    @property
    def id(self):return f'{self.profile}-{self.seed}'
    def record(self):return dict(id=self.id,profile=self.profile,seed=self.seed,demand=list(self.demand),shocks=[asdict(s) for s in self.shocks])

def registry(weeks=20,seeds=10):
    if weeks<14 or seeds<2:raise ValueError('invalid registry dimensions')
    return [Case(p,k,tuple(d),tuple(s)) for p in PROFILES for k in range(400,400+seeds) for d,s in [scenario(p,weeks,k)]]

class Controller:
    """Prepare four callbacks from the allowed information set, then execute once."""
    def __init__(self,method,profile,seed,weeks,horizon,samples):
        self.method=method;self.profile=profile;self.seed=seed;self.weeks=weeks;self.horizon=horizon;self.samples=samples;self.f=4.
        self.local=method in ('fixed','demand_match','v03_selected')
        self.global_view=method not in ('fixed','demand_match','v03_selected','reserve16')
        if self.local:self.p=make_policies(AdaptiveConfig(method='ses',alpha=.1,gain=.25,z=1) if method=='v03_selected' else method)
    def prepare(self,env,demand,shock):
        if self.local:return self.p,'local',False
        self.f=.7*self.f+.3*demand
        if self.method=='reserve16':return mode_policies('reserve16',Config(),self.f),'reserve16',False
        if self.method=='central_mpc12':
            from asc_lab.planning.optimization import central_plan
            if shock!=Shock():raise ValueError('MPC requires normal supply')
            b=BeerGame(env.c);b.week=env.week;b.stock=env.stock[:];b.backlog=env.backlog[:];b.outstanding=env.outstanding[:];b.orders=deepcopy(env.orders)
            b.goods=[[g.get(env.week+t,0) for t in range(1,env.c.ship_delay+1)] for g in env.goods];b.validate()
            h=min(12,self.weeks-env.week);p=central_plan(b,[demand]+[max(0,round(self.f))]*(h-1),cap=60,time_limit=10)
            if not p.optimal:raise RuntimeError('uncertified MPC solve')
            return [lambda o,q=q:q for q in p.orders[0]],'milp',False
        # Same random forecasts across ablation cells and candidate policies.
        rng=Random(self.seed*100003+env.week);paths=[]
        for _ in range(self.samples):
            ds=[demand];ss=[shock];down=shock.production==0
            for _ in range(self.horizon-1):
                ds.append(max(0,round(self.f)+rng.randint(-3,3)))
                down=self.profile in ('outage','compound') and rng.random()<(.6 if down else .12)
                ss.append(draw_shock(self.profile,rng,down))
            paths.append((ds,ss))
        scores=[]
        for mode in MODES:
            costs=[];fills=[]
            for ds,ss in paths:
                sim=deepcopy(env);f=self.f;trace=[]
                for t,(d,s) in enumerate(zip(ds,ss)):
                    if t:f=.7*f+.3*d
                    trace.extend(sim.step(d,s,mode_policies(mode,sim.c,f)))
                m=measure(trace);costs.append(m['cost']+2*m['terminal_backlog']);fills.append(m['fill'])
            score=max(costs) if self.method=='worst' else cvar(costs) if self.method.startswith('cvar') else mean(costs)
            scores.append((mode,score,mean(fills)))
        service=self.method.endswith('_service');feasible=[x for x in scores if x[2]>=.95];fallback=service and not feasible
        choice=min(feasible if service and feasible else scores,key=lambda x:(-x[2],x[1],x[0]) if fallback else (x[1],x[0]))[0]
        return mode_policies(choice,env.c,self.f),choice,fallback

def run_case(case,method,horizon=5,samples=5):
    if method not in METHODS or method=='central_mpc12' and case.profile!='normal':raise ValueError('unsupported policy/scenario')
    env=StressGame();p=Controller(method,case.profile,case.seed,len(case.demand),horizon,samples);trace=[];fallbacks=0
    for d,s in zip(case.demand,case.shocks):
        snapshot=deepcopy(env) if p.global_view else None
        policies,mode,fallback=p.prepare(snapshot,None if p.local else d,s if p.global_view else None);fallbacks+=fallback
        trace.extend(dict(mode=mode,**r) for r in env.step(d,s,policies))
    m=measure(trace);r,c=recovery(trace,case.shocks)
    return dict(case=case.id,profile=case.profile,seed=case.seed,policy=method,**m,recovery_weeks=r,recovery_censored=c,fallbacks=fallbacks),trace

def paired_interval(a,b,seed=17,n=1000):
    if len(a)!=len(b) or not a:raise ValueError('unpaired')
    d=[x-y for x,y in zip(a,b)];rng=Random(seed);boot=sorted(mean(rng.choices(d,k=len(d))) for _ in range(n))
    return mean(d),boot[int(.025*(n-1))],boot[int(.975*(n-1))]

def summarize(rows):
    out=[];effects=[]
    for profile in PROFILES:
        groups={m:sorted([r for r in rows if r['profile']==profile and r['policy']==m],key=lambda r:r['seed']) for m in METHODS};ref=groups['demand_match']
        for m,rs in groups.items():
            if not rs:continue
            if [r['case'] for r in rs]!=[r['case'] for r in ref]:raise ValueError('incomplete paired block')
            delta,lo,hi=paired_interval([r['cost'] for r in rs],[r['cost'] for r in ref]);fd,fl,fh=paired_interval([r['fill'] for r in rs],[r['fill'] for r in ref]);app=[r for r in rs if r['recovery_censored'] is not None]
            out.append(dict(profile=profile,policy=m,n=len(rs),cost=mean(r['cost'] for r in rs),cvar75=cvar([r['cost'] for r in rs]),fill=mean(r['fill'] for r in rs),service_pass=mean(r['fill']>=.95 for r in rs),backlog=mean(r['terminal_backlog'] for r in rs),recovered=sum(r['recovery_censored'] is False for r in app),recovery_n=len(app),fallbacks=sum(r['fallbacks'] for r in rs),cost_delta=delta,cost_lo=lo,cost_hi=hi,fill_delta=fd,fill_lo=fl,fill_hi=fh))
        for name,x,y in [('risk_only','cvar','mean'),('service_only','mean_service','mean'),('risk_with_service','cvar_service','mean_service'),('service_with_risk','cvar_service','cvar')]:
            for k in ('cost','fill'):
                d,l,h=paired_interval([r[k] for r in groups[x]],[r[k] for r in groups[y]])
                effects.append(dict(profile=profile,contrast=name,metric=k,delta=d,lo=l,hi=h))
    return out,effects

def benchmark(output,weeks=20,seeds=10,horizon=5,samples=5,include_mpc=True):
    if horizon<1 or samples<2:raise ValueError('invalid planner dimensions')
    out=Path(output);out.mkdir(parents=True,exist_ok=True);cases=registry(weeks,seeds);rows=[];traces=[]
    payload=json.dumps([c.record() for c in cases],sort_keys=True,separators=(',',':'));(out/'scenarios.json').write_text(payload+'\n')
    for c in cases:
        for method in METHODS:
            if method=='central_mpc12' and (not include_mpc or c.profile!='normal'):continue
            r,trace=run_case(c,method,horizon,samples);rows.append(r);traces.extend(dict(case=c.id,policy=method,**x) for x in trace)
        print(c.id,flush=True)
    summary,effects=summarize(rows)
    for name,rs in [('episodes',rows),('trace',traces),('summary',summary),('ablations',effects)]:
        with (out/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
    manifest=dict(version='1.0',weeks=weeks,seeds=seeds,horizon=horizon,samples=samples,include_mpc=include_mpc,cases=len(cases),episodes=len(rows),node_weeks=len(traces),scenario_sha256=hashlib.sha256(payload.encode()).hexdigest(),bootstrap_reps=1000)
    data=dict(manifest=manifest,summary=summary,ablations=effects);(out/'report.json').write_text(json.dumps(data,indent=2)+'\n');return data

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',default='results/v1');p.add_argument('--weeks',type=int,default=20);p.add_argument('--seeds',type=int,default=10);p.add_argument('--horizon',type=int,default=5);p.add_argument('--samples',type=int,default=5);p.add_argument('--no-mpc',action='store_true');a=p.parse_args();print(benchmark(a.output,a.weeks,a.seeds,a.horizon,a.samples,not a.no_mpc)['manifest'])
