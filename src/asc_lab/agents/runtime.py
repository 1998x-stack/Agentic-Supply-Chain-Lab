"""Local-role controller and deterministic environment replay."""
from dataclasses import asdict
from asc_lab.agents.harness import Budget, Harness
from asc_lab.agents.protocol import observation_payload, validate_orders
from asc_lab.environments.beer_game import ROLES
from asc_lab.environments.stress import StressGame, measure, recovery


def run_episode(case, adapter_factory, budget=Budget()):
    if not case.demand or len(case.demand) != len(case.shocks):
        raise ValueError('invalid episode')
    env = StressGame()
    agents = {r: Harness(r, adapter_factory(r), budget) for r in ROLES}
    decisions, rows = [], []
    for d, shock in zip(case.demand, case.shocks):
        week = env.week + 1
        def policy(obs):
            q, event = agents[obs.role].decide(obs, week)
            decisions.append(event)
            return q
        rows.extend(env.step(d, shock, [policy]*4))
    r, censored = recovery(rows, case.shocks)
    metrics = dict(**measure(rows), recovery_weeks=r, recovery_censored=censored,
                   fallbacks=sum(e['fallback'] is not None for e in decisions),
                   model_calls=sum(e['model_calls'] for e in decisions),
                   tool_calls=sum(e['tool_calls'] for e in decisions),
                   input_bytes=sum(e['input_bytes'] for e in decisions),
                   output_bytes=sum(e['output_bytes'] for e in decisions))
    return dict(schema_version='1', case=case.record(), budget=asdict(budget), metrics=metrics, decisions=decisions, trace=rows)


def replay(case, record):
    """Re-execute recorded orders, verify observations and physical trace. No model calls."""
    import json
    if record['schema_version'] != '1' or json.dumps(case.record(), sort_keys=True) != json.dumps(record['case'], sort_keys=True):
        raise ValueError('scenario mismatch')
    cap = Budget(**record['budget']).order_cap
    events = record['decisions']
    if len(events) != 4*len(case.demand):
        raise ValueError('decision count mismatch')
    env = StressGame(); rows = []
    for t, (d, shock) in enumerate(zip(case.demand, case.shocks)):
        block = events[4*t:4*t+4]
        if [e['role'] for e in block] != list(ROLES) or any(e['week'] != t+1 for e in block):
            raise ValueError('decision identity mismatch')
        orders = validate_orders({e['role']:e['order'] for e in block}, cap)
        def policy(obs):
            i = ROLES.index(obs.role)
            if observation_payload(obs) != block[i]['observation']:
                raise ValueError('observation mismatch')
            return orders[i]
        rows.extend(env.step(d, shock, [policy]*4))
    if rows != record['trace']:
        raise ValueError('physical trace mismatch')
    return rows
