"""Bounded local decision loop; adapters receive JSON, never environment objects."""
import json
from dataclasses import dataclass
from asc_lab.agents.protocol import observation_payload
from asc_lab.agents.tools import ToolRegistry


@dataclass(frozen=True)
class Budget:
    model_calls: int = 3
    tool_calls: int = 2
    request_bytes: int = 8192
    response_bytes: int = 2048
    order_cap: int = 60
    history_size: int = 8

    def __post_init__(self):
        for k in ('model_calls', 'tool_calls', 'request_bytes', 'response_bytes', 'order_cap', 'history_size'):
            v = getattr(self, k)
            if type(v) is not int or v < (1 if k in ('model_calls', 'request_bytes', 'response_bytes') else 0):
                raise ValueError('invalid budget: ' + k)


def strict_json(raw):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    def reject(_):
        raise ValueError('nonfinite JSON')
    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject)


class Harness:
    def __init__(self, role, adapter, budget=Budget(), tools=None):
        self.role, self.adapter, self.budget = role, adapter, budget
        self.tools = ToolRegistry() if tools is None else tools
        self.history = []

    def decide(self, observation, week):
        if observation.role != self.role:
            raise ValueError('role mismatch')
        b = self.budget
        payload = observation_payload(observation)
        trace = dict(week=week, role=self.role, adapter=self.adapter.name, observation=payload,
                     history=self.history[:], model_calls=0, tool_calls=0, input_bytes=0,
                     output_bytes=0, events=[], fallback=None)
        results = []
        order = None
        reason = 'model_budget'
        for _ in range(b.model_calls):
            ctx = dict(schema_version='1', week=week, observation=payload, demand_history=self.history[:],
                       tools=list(self.tools.names), tool_results=results, order_cap=b.order_cap,
                       instruction='Minimize inventory/backlog cost while maintaining service. Return exactly {"order":integer} or {"tool":name,"args":{}}. No future demand is available.')
            request = json.dumps(ctx, sort_keys=True, allow_nan=False)
            n = len(request.encode())
            if n > b.request_bytes:
                reason = 'request_budget'; break
            trace['model_calls'] += 1
            trace['input_bytes'] += n
            try:
                raw = self.adapter.complete(request)
            except Exception:
                reason = 'adapter_error'; break
            if not isinstance(raw, str):
                reason = 'invalid_response'; break
            try:
                size = len(raw.encode())
            except UnicodeError:
                reason = 'invalid_response'; break
            trace['output_bytes'] += size
            if size > b.response_bytes:
                reason = 'response_budget'; break
            try:
                action = strict_json(raw)
            except (ValueError, RecursionError):
                reason = 'invalid_json'; break
            if not isinstance(action, dict):
                reason = 'invalid_action'; break
            if set(action) == {'order'}:
                q = action['order']
                if type(q) is not int or not 0 <= q <= b.order_cap:
                    reason = 'invalid_order'; break
                order = q
                trace['events'].append({'action': 'order', 'order': q})
                break
            if set(action) != {'tool', 'args'} or type(action['tool']) is not str:
                reason = 'invalid_action'; break
            if trace['tool_calls'] >= b.tool_calls:
                reason = 'tool_budget'; break
            trace['tool_calls'] += 1
            try:
                result = self.tools.call(action['tool'], action['args'], observation, tuple(self.history), b.order_cap)
            except Exception:
                reason = 'tool_error'; break
            event = {'action': 'tool', 'name': action['tool'], 'result': result}
            results.append(event)
            trace['events'].append(event)
        if order is None:
            order = min(b.order_cap, observation.demand)
            trace['fallback'] = reason
        trace['order'] = order
        self.history = (self.history + [observation.demand])[-b.history_size:] if b.history_size else []
        return order, trace
