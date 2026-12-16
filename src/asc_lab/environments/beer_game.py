"""Four-echelon periodic-review Beer Game with explicit order and shipment delays."""
from dataclasses import dataclass
from random import Random
from statistics import mean, pvariance, stdev
import argparse
import csv
from pathlib import Path

ROLES = ('retailer', 'wholesaler', 'distributor', 'factory')

@dataclass(frozen=True)
class Config:
    order_delay: int = 1
    ship_delay: int = 2
    initial_stock: int = 12
    initial_demand: int = 4
    holding_cost: float = 0.5
    backlog_cost: float = 1.0

    def __post_init__(self):
        if any(type(x) is not int or x < 1 for x in (self.order_delay, self.ship_delay)):
            raise ValueError('delays must be positive integers')
        if any(type(x) is not int or x < 0 for x in (self.initial_stock, self.initial_demand)):
            raise ValueError('initial quantities must be nonnegative integers')
        if not all(0 <= x < float('inf') for x in (self.holding_cost, self.backlog_cost)):
            raise ValueError('costs must be finite and nonnegative')

@dataclass(frozen=True)
class Observation:
    role: str
    demand: int
    stock: int
    backlog: int
    outstanding: int
    target: int
    initial_demand: int
    initial_stock: int

    @property
    def position(self):
        return self.stock - self.backlog + self.outstanding


def fixed(o):
    return o.initial_demand


def demand_match(o):
    return o.demand


def base_stock(o):
    return max(0, o.target - o.position)


def reactive(o):
    return max(0, round(o.demand + 0.5 * (o.initial_stock - o.stock + o.backlog)))

POLICIES = {'fixed': fixed, 'demand_match': demand_match, 'base_stock': base_stock, 'reactive': reactive}


class BeerGame:
    def __init__(self, config=Config()):
        self.c = config
        c = config
        self.stock = [c.initial_stock] * 4
        self.backlog = [0] * 4
        self.goods = [[c.initial_demand] * c.ship_delay for _ in ROLES]
        self.orders = [[c.initial_demand] * c.order_delay for _ in range(3)]
        self.outstanding = [sum(self.goods[i]) + (sum(self.orders[i]) if i < 3 else 0) for i in range(4)]
        self.target = [c.initial_stock + x for x in self.outstanding]
        self.week = 0
        self.validate()

    def validate(self):
        for i in range(4):
            expected = sum(self.goods[i])
            if i < 3:
                expected += sum(self.orders[i]) + self.backlog[i+1]
            if self.outstanding[i] != expected:
                raise RuntimeError(f'outstanding conservation violated at {ROLES[i]}')
            if min(self.stock[i], self.backlog[i], self.outstanding[i]) < 0 or (self.stock[i] and self.backlog[i]):
                raise RuntimeError('invalid inventory or backlog')

    def step(self, demand, policies):
        if type(demand) is not int or demand < 0 or len(policies) != 4:
            raise ValueError('nonnegative integer demand and four policies required')
        # Work on copies so invalid policy output cannot partially mutate the environment.
        goods = [q[1:] + [0] for q in self.goods]
        orders = [q[1:] + [0] for q in self.orders]
        arrivals = [q[0] for q in self.goods]
        incoming = [demand] + [q[0] for q in self.orders]
        stock, backlog, outstanding, shipped, fill = [], [], [], [], []
        for i in range(4):
            available = self.stock[i] + arrivals[i]
            owed = self.backlog[i] + incoming[i]
            sent = min(available, owed)
            stock.append(available - sent)
            backlog.append(owed - sent)
            outstanding.append(self.outstanding[i] - arrivals[i])
            shipped.append(sent)
            fill.append(max(0, sent - self.backlog[i]))  # FIFO: older backlog first
            if i > 0:
                goods[i-1][-1] += sent
        decisions = [p(Observation(ROLES[i], incoming[i], stock[i], backlog[i], outstanding[i], self.target[i], self.c.initial_demand, self.c.initial_stock)) for i, p in enumerate(policies)]
        if any(type(q) is not int or q < 0 for q in decisions):
            raise ValueError('policies must return nonnegative integers')
        for i, q in enumerate(decisions):
            outstanding[i] += q
            if i < 3:
                orders[i][-1] += q
            else:
                goods[i][-1] += q  # unlimited external production with shipment delay
        self.stock, self.backlog, self.outstanding = stock, backlog, outstanding
        self.goods, self.orders = goods, orders
        self.week += 1
        self.validate()
        return [dict(week=self.week, role=ROLES[i], demand=incoming[i], received=arrivals[i], shipped=shipped[i], immediate_fill=fill[i], stock=stock[i], backlog=backlog[i], outstanding=outstanding[i], order=decisions[i], cost=self.c.holding_cost*stock[i]+self.c.backlog_cost*backlog[i]) for i in range(4)]


def demand_path(scenario, weeks, seed):
    rng = Random(seed)
    if scenario == 'steady':
        return [4]*weeks
    if scenario == 'step':
        return [4 if t < 4 else 8 for t in range(weeks)]
    if scenario == 'random':
        return [rng.randint(2, 10) for _ in range(weeks)]
    raise ValueError('unknown scenario')


def run(policy, demands, config=Config()):
    demands = list(demands)
    if not demands:
        raise ValueError('at least one demand observation required')
    env = BeerGame(config)
    trace = [row for d in demands for row in env.step(d, [POLICIES[policy]]*4)]
    retail = trace[::4]
    total_demand = sum(r['demand'] for r in retail)
    variance = pvariance([r['demand'] for r in retail])
    return trace, dict(cost=sum(r['cost'] for r in trace), fill_rate=sum(r['immediate_fill'] for r in retail)/total_demand if total_demand else None, bullwhip=pvariance([r['order'] for r in trace[3::4]])/variance if variance else None, terminal_backlog=sum(r['backlog'] for r in trace[-4:]))


def benchmark(output, weeks=25, repeats=30, seed=42):
    if weeks < 2 or repeats < 2:
        raise ValueError('weeks and repeats must be at least 2')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    records, traces = [], []
    for scenario in ('steady', 'step', 'random'):
        for k in range(repeats if scenario == 'random' else 1):
            d = demand_path(scenario, weeks, seed+k)
            for policy in POLICIES:
                trace, result = run(policy, d)
                meta = dict(scenario=scenario, seed=seed+k, policy=policy)
                records.append(meta | result)
                traces.extend(meta | r for r in trace)
    for filename, rows in [('episodes.csv', records), ('trace.csv', traces)]:
        with (output/filename).open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    lines = ['# Phase 1 baseline results', '', f'Weeks: {weeks}; random repeats: {repeats}; initial seed: {seed}.', '', '| Scenario | Policy | Mean cost | Cost SD | Retail immediate fill | Factory bullwhip | Mean terminal backlog |', '|---|---|---:|---:|---:|---:|---:|']
    for scenario in ('steady', 'step', 'random'):
        for policy in POLICIES:
            rs = [r for r in records if r['scenario']==scenario and r['policy']==policy]
            avg = lambda key: mean(r[key] for r in rs)
            costs = [r['cost'] for r in rs]
            ratios = [r['bullwhip'] for r in rs if r['bullwhip'] is not None]
            bw = f'{mean(ratios):.3f}' if ratios else 'N/A'
            sd = f'{stdev(costs):.2f}' if len(costs)>1 else 'N/A'
            lines.append(f"| {scenario} | {policy} | {avg('cost'):.2f} | {sd} | {avg('fill_rate'):.2%} | {bw} | {avg('terminal_backlog'):.2f} |")
    lines += ['', 'Synthetic demand; all policies use the same seed paths. No LLM or real business data. Cost excludes terminal inventory/obligation penalties and external procurement. Lower bullwhip alone is not evidence of a better policy; check fill and backlog. Deterministic scenarios are single runs.']
    (output/'baseline.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='results')
    parser.add_argument('--weeks', type=int, default=25)
    parser.add_argument('--repeats', type=int, default=30)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    benchmark(args.output, args.weeks, args.repeats, args.seed)
