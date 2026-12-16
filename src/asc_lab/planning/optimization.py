"""LP relaxation and exact integer FIFO planning for the V0.1 Beer Game."""
from dataclasses import dataclass
from math import isfinite
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix
from asc_lab.environments.beer_game import BeerGame, Config

@dataclass(frozen=True)
class Plan:
    orders: tuple
    objective: float
    lower_bound: float
    gap: float
    optimal: bool


def solve_plan(stock, backlog, goods, orders, demand, config=Config(), *, cap=60, integer=True, local_lead=None, time_limit=15):
    """Pre-week state, known current demand + assumed future path. Local mode has one node.

    Integer orders and binary stock/backlog exclusivity enforce simulator FIFO.
    LP removes exclusivity/integrality; its optimum is only a lower bound.
    """
    n=len(stock); T=len(demand); c=config
    if n not in (1,4) or T<1 or type(cap) is not int or cap<1 or not isfinite(time_limit) or time_limit<=0:
        raise ValueError('invalid dimensions, cap or solver time limit')
    if len(backlog)!=n or len(goods)!=n or len(orders)!=n-1 or (n==1 and (type(local_lead) is not int or local_lead<1)) or (n==4 and local_lead is not None):
        raise ValueError('invalid network or local lead')
    if n==4 and (any(len(x)!=c.ship_delay for x in goods) or any(len(x)!=c.order_delay for x in orders)):
        raise ValueError('pipeline length mismatch')
    if any(type(x) is not int or x<0 for x in [*stock,*backlog,*demand,*(v for q in goods for v in q),*(v for q in orders for v in q)]):
        raise ValueError('nonnegative integer state and demand required')
    # Safe bound: all initial physical goods + possible external replenishment;
    # and all possible cumulative demand including orders already in flight.
    M=max(1,sum(stock)+sum(map(sum,goods))+T*cap,sum(backlog)+sum(map(sum,orders))+T*cap+sum(demand))
    def ix(k,i,t): return (k*n+i)*T+t
    N=5*n*T # I, B, shipments, replenishment, stock-side indicator
    cost=np.zeros(N); ub=np.full(N,float(M)); integ=np.zeros(N,dtype=int)
    eq=[]; er=[]; le=[]; lr=[]
    def add(target,rhs,terms,b): target.append(terms);rhs.append(b)
    for i in range(n):
        for t in range(T):
            I,B,F,Q,Z=[ix(k,i,t) for k in range(5)]
            cost[I]=c.holding_cost;cost[B]=c.backlog_cost;ub[Q]=cap;ub[Z]=1
            if integer: integ[Q]=integ[Z]=1
            a={I:1,F:1}; b=stock[i] if t==0 else 0
            if t:a[ix(0,i,t-1)]=-1
            # Local assumed pipeline can extend to nominal lead; central queue is exact.
            if t<len(goods[i]): b+=goods[i][t]
            delay=local_lead if n==1 else c.ship_delay
            if t>=delay:a[ix(3 if i==n-1 else 2,i if i==n-1 else i+1,t-delay)]=-1
            add(eq,er,a,b)
            a={B:1,F:1}; b=backlog[i] if t==0 else 0
            if t:a[ix(1,i,t-1)]=-1
            if i==0:b+=demand[t]
            elif t<c.order_delay:b+=orders[i-1][t]
            else:a[ix(3,i-1,t-c.order_delay)]=-1
            add(eq,er,a,b)
            if integer:
                add(le,lr,{I:1,Z:-M},0);add(le,lr,{B:1,Z:M},M)
    def sparse(rows):
        r=[];j=[];v=[]
        for k,row in enumerate(rows):
            for col,val in row.items():r.append(k);j.append(col);v.append(val)
        return coo_matrix((v,(r,j)),shape=(len(rows),N)).tocsc()
    A=sparse(eq); E=np.asarray(er,dtype=float)
    if integer:
        C=sparse(le); U=np.asarray(lr,dtype=float)
        res=milp(cost,integrality=integ,bounds=Bounds(np.zeros(N),ub),constraints=[LinearConstraint(A,E,E),LinearConstraint(C,-np.inf,U)],options={'time_limit':time_limit,'mip_rel_gap':0.0})
        if res.x is None or res.status not in (0,1): raise RuntimeError(f'MILP failure: {res.message}')
        optimal=res.status==0; bound=float(res.mip_dual_bound); gap=float(res.mip_gap)
    else:
        res=linprog(cost,A_eq=A,b_eq=E,bounds=list(zip(np.zeros(N),ub)),method='highs',options={'time_limit':time_limit})
        if not res.success: raise RuntimeError(f'LP failure: {res.message}')
        optimal=True;bound=float(res.fun);gap=0.
    q=tuple(tuple(float(res.x[ix(3,i,t)]) for i in range(n)) for t in range(T))
    if integer:
        if any(abs(x-round(x))>1e-5 for row in q for x in row):raise RuntimeError('nonintegral incumbent')
        q=tuple(tuple(round(x) for x in row) for row in q)
    return Plan(q,float(res.fun),bound,gap,optimal)


def central_plan(env, demand, **kwargs):
    return solve_plan(env.stock,env.backlog,env.goods,env.orders,demand,env.c,**kwargs)


def execute(env, demand, order):
    return env.step(demand,[lambda o,q=q:q for q in order])


def oracle(demand, config=Config(), **kwargs):
    env=BeerGame(config)
    lp=central_plan(env,demand,integer=False,**kwargs)
    ip=central_plan(env,demand,integer=True,**kwargs)
    trace=[r for d,q in zip(demand,ip.orders) for r in execute(env,d,q)]
    actual=sum(r['cost'] for r in trace)
    if abs(actual-ip.objective)>1e-5 or lp.objective>actual+1e-5:
        raise RuntimeError('oracle replay or lower-bound mismatch')
    return lp,ip,trace


def mpc(demand, config=Config(), *, centralized=True, horizon=6, alpha=.3, cap=60, time_limit=15):
    """Replan each week with current observation and causal SES; never see future values."""
    if type(horizon) is not int or horizon<1 or not 0<alpha<=1:raise ValueError('invalid MPC parameters')
    env=BeerGame(config); forecast=[float(config.initial_demand)]*4;trace=[];solves=[]
    for t,d in enumerate(demand):
        incoming=[d]+[q[0] for q in env.orders]
        forecast=[(1-alpha)*f+alpha*x for f,x in zip(forecast,incoming)]
        H=min(horizon,len(demand)-t)
        pred=lambda i:[incoming[i]]+[max(0,round(forecast[i]))]*(H-1)
        if centralized:
            p=central_plan(env,pred(0),cap=cap,time_limit=time_limit);action=p.orders[0];solves.append(p)
        else:
            action=[]
            for i in range(4):
                lead=config.ship_delay+(config.order_delay if i<3 else 0)
                pipe=env.goods[i][:]+[0]*max(0,lead-len(env.goods[i]))
                # Unshipped outstanding orders are not known to arrive at a definite time.
                # Nominal assumption: all remaining outstanding arrives at index lead-1.
                pipe[lead-1]+=env.outstanding[i]-sum(env.goods[i])
                p=solve_plan([env.stock[i]],[env.backlog[i]],[pipe],[],pred(i),config,cap=cap,local_lead=lead,time_limit=time_limit)
                action.append(p.orders[0][0]);solves.append(p)
        trace.extend(execute(env,d,action))
    return trace,solves
