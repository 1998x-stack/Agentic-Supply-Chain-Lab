"""Stochastic Beer Game extension; V0.1 state transition remains unchanged."""
from dataclasses import dataclass
from copy import deepcopy
from math import ceil
from random import Random
from statistics import mean, pvariance
from asc_lab.environments.beer_game import Config, Observation, ROLES, POLICIES
from asc_lab.policies.inventory import AdaptiveConfig, make_policies

PROFILES = ('normal', 'delay', 'outage', 'compound')
MODES = ('match', 'reserve8', 'reserve16', 'reserve24')
METHODS = ('demand_match', 'v03_selected', 'reserve16', 'mean_plan', 'worst_plan', 'cvar_service')

@dataclass(frozen=True)
class Shock:
    extra: tuple = (0, 0, 0, 0)  # extra weeks per shipment destination
    production: int | None = None
    dispatch: int | None = None  # each node, including retail fulfillment
    storage: int | None = None   # each node, receiving gate before dispatch

    def __post_init__(self):
        if len(self.extra) != 4 or any(type(x) is not int or x < 0 for x in self.extra):
            raise ValueError('invalid delays')
        if any(x is not None and (type(x) is not int or x < 0) for x in (self.production, self.dispatch, self.storage)):
            raise ValueError('invalid capacity')


def limited(q, cap):
    return q if cap is None else min(q, cap)


class StressGame:
    def __init__(self, config=Config()):
        self.c = config
        self.week = 0
        self.stock = [config.initial_stock] * 4
        self.backlog = [0] * 4
        self.goods = [{t: config.initial_demand for t in range(1, config.ship_delay+1)} for _ in ROLES]
        self.orders = [[config.initial_demand]*config.order_delay for _ in range(3)]
        self.pending = 0
        self.outstanding = [sum(g.values()) + (sum(self.orders[i]) if i<3 else 0) for i,g in enumerate(self.goods)]
        self.target = [config.initial_stock+x for x in self.outstanding]
        self.validate()

    def validate(self):
        for i in range(4):
            expected = sum(self.goods[i].values()) + (sum(self.orders[i])+self.backlog[i+1] if i<3 else self.pending)
            if self.outstanding[i] != expected or min(self.stock[i],self.backlog[i],self.outstanding[i])<0:
                raise RuntimeError('order conservation failed')
        if self.pending<0 or any(t<=self.week or q<0 for g in self.goods for t,q in g.items()):
            raise RuntimeError('invalid pipeline')

    def step(self, demand, shock, policies):
        if type(demand) is not int or demand<0 or len(policies)!=4:
            raise ValueError('invalid demand or policies')
        if shock.storage is not None and any(s>shock.storage for s in self.stock):
            raise ValueError('storage cap below current stock; no forced disposal')
        c=self.c; t=self.week+1
        goods=[g.copy() for g in self.goods]; orders=[q[1:]+[0] for q in self.orders]
        incoming=[demand]+[q[0] for q in self.orders]
        stock=[];backlog=[];out=[];arr=[];sent=[];fills=[];deferred=[]
        def schedule(i, when, q):
            if q: goods[i][when]=goods[i].get(when,0)+q
        for i in range(4):
            due=goods[i].pop(t,0)
            receive=limited(due,None if shock.storage is None else shock.storage-self.stock[i])
            schedule(i,t+1,due-receive);deferred.append(due-receive)
            a=self.stock[i]+receive; b=self.backlog[i]+incoming[i]
            f=limited(min(a,b),shock.dispatch)
            stock.append(a-f);backlog.append(b-f);out.append(self.outstanding[i]-receive)
            arr.append(receive);sent.append(f);fills.append(max(0,f-self.backlog[i]))
            if i>0: schedule(i-1,t+c.ship_delay+shock.extra[i-1],f)
        q=[p(Observation(ROLES[i],incoming[i],stock[i],backlog[i],out[i],self.target[i],c.initial_demand,c.initial_stock)) for i,p in enumerate(policies)]
        if any(type(x) is not int or x<0 for x in q): raise ValueError('invalid order')
        for i,x in enumerate(q):
            out[i]+=x
            if i<3:orders[i][-1]+=x
        pending=self.pending+q[3];release=limited(pending,shock.production);pending-=release
        schedule(3,t+c.ship_delay+shock.extra[3],release)
        self.stock,self.backlog,self.outstanding,self.goods,self.orders,self.pending,self.week=stock,backlog,out,goods,orders,pending,t
        self.validate()
        return [dict(week=t,role=ROLES[i],demand=incoming[i],received=arr[i],shipped=sent[i],immediate_fill=fills[i],stock=stock[i],backlog=backlog[i],outstanding=out[i],order=q[i],cost=c.holding_cost*stock[i]+c.backlog_cost*backlog[i],deferred=deferred[i],production_release=release if i==3 else 0,production_pending=pending if i==3 else 0) for i in range(4)]


def draw_shock(profile,rng,outage=False):
    if profile not in PROFILES: raise ValueError('unknown profile')
    extra=tuple(rng.choice((0,0,0,1,2)) for _ in ROLES) if profile in ('delay','compound') else (0,)*4
    return Shock(extra,0 if outage else (8 if profile in ('outage','compound') else None),10 if profile=='compound' else None,24 if profile=='compound' else None)


def scenario(profile,weeks,seed):
    """Paired realized paths: factory outage weeks 8–11, fixed across policies."""
    d=Random(seed);r=Random(seed+100000)
    return [d.randint(2,10) for _ in range(weeks)],[draw_shock(profile,r,profile in ('outage','compound') and 8<=t<=11) for t in range(1,weeks+1)]


def mode_policies(mode,c,forecast):
    if mode=='match':return [POLICIES['demand_match']]*4
    if mode not in MODES:raise ValueError('unknown mode')
    buffer=int(mode[7:])
    def p(o):
        lead=c.ship_delay+(0 if o.role=='factory' else c.order_delay)
        target=lead*forecast+buffer
        return max(0,round(.5*forecast+.5*(target-o.position)))
    return [p]*4


def cvar(values,beta=.75):
    """Empirical expected shortfall, with fractional mass at quantile boundary."""
    if not values or not 0<=beta<1:raise ValueError('invalid CVaR')
    xs=sorted(values,reverse=True);mass=len(xs)*(1-beta);whole=int(mass)
    return (sum(xs[:whole])+(mass-whole)*xs[whole] if whole<len(xs) else sum(xs))/mass


def measure(trace):
    retail=trace[::4];d=[r['demand'] for r in retail];v=pvariance(d)
    return dict(cost=sum(r['cost'] for r in trace),fill=sum(r['immediate_fill'] for r in retail)/sum(d) if sum(d) else 1.,bullwhip=pvariance([r['order'] for r in trace[3::4]])/v if v else None,terminal_backlog=sum(r['backlog'] for r in trace[-4:]),terminal_stock=sum(r['stock'] for r in trace[-4:]),terminal_outstanding=sum(r['outstanding'] for r in trace[-4:]))


def choose(env,d,shock,profile,forecast,rng,mode,*,horizon=10,samples=6):
    """Finite candidate stochastic policy search, common random numbers, first action only."""
    if mode not in ('mean_plan','worst_plan','cvar_service') or horizon<1 or samples<2:raise ValueError('invalid planner')
    paths=[]
    for _ in range(samples):
        ds=[d];ss=[shock];down=shock.production==0
        for _ in range(horizon-1):
            ds.append(max(0,round(forecast)+rng.randint(-3,3)))
            down=profile in ('outage','compound') and rng.random()<(.6 if down else .12)
            ss.append(draw_shock(profile,rng,down))
        paths.append((ds,ss))
    scores=[]
    for candidate in MODES:
        costs=[];fills=[]
        for ds,ss in paths:
            sim=deepcopy(env);f=forecast;trace=[]
            for t,(dd,s) in enumerate(zip(ds,ss)):
                if t:f=.7*f+.3*dd
                trace.extend(sim.step(dd,s,mode_policies(candidate,sim.c,f)))
            m=measure(trace);costs.append(m['cost']+2*m['terminal_backlog']);fills.append(m['fill'])
        objective=mean(costs) if mode=='mean_plan' else max(costs) if mode=='worst_plan' else cvar(costs)
        scores.append((candidate,objective,mean(fills)))
    feasible=[x for x in scores if x[2]>=.95]
    chosen=min(feasible or scores,key=lambda x:(x[1],x[0]) if feasible else (-x[2],x[1],x[0])) if mode=='cvar_service' else min(scores,key=lambda x:(x[1],x[0]))
    return chosen[0],mode=='cvar_service' and not feasible


def recovery(trace,shocks):
    ends=[i for i,s in enumerate(shocks) if s.production==0]
    if not ends:return None,None
    retail=trace[::4];end=ends[-1]
    for i in range(end+1,len(retail)-2):
        if all(r['immediate_fill']>=.95*r['demand'] for r in retail[i:i+3]):return i+2-end,False
    return len(retail)-1-end,True


def run(method,profile,demands,shocks,seed,*,horizon=10,samples=6):
    if method not in METHODS or len(demands)!=len(shocks) or not demands:raise ValueError('invalid episode')
    env=StressGame();f=4.;rng=Random(seed+200000);trace=[];fallback=0;choices=[]
    adaptive=make_policies(AdaptiveConfig(method='ses',alpha=.1,gain=.25,z=1),env.c)
    for d,s in zip(demands,shocks):
        f=.7*f+.3*d
        if method=='demand_match':p=mode_policies('match',env.c,f);choice='match'
        elif method=='v03_selected':p=adaptive;choice='v03_selected'
        elif method=='reserve16':p=mode_policies(method,env.c,f);choice=method
        else:
            choice,failed=choose(env,d,s,profile,f,rng,method,horizon=horizon,samples=samples);fallback+=failed
            p=mode_policies(choice,env.c,f)
        choices.append(choice);trace.extend(env.step(d,s,p))
    m=measure(trace);r,censored=recovery(trace,shocks)
    return dict(**m,recovery_weeks=r,recovery_censored=censored,service_fallbacks=fallback),trace,choices
