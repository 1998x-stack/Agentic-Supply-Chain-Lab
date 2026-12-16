"""Provider-neutral interface and offline deterministic test doubles."""
import json
from typing import Protocol


class ModelAdapter(Protocol):
    name: str

    def complete(self, request: str) -> str: ...


class DeterministicAdapter:
    def __init__(self, mode='direct'):
        if mode not in ('direct', 'tool', 'invalid', 'error', 'loop'):
            raise ValueError('unknown stub mode')
        self.mode = mode
        self.name = 'stub-' + mode

    def complete(self, request):
        ctx = json.loads(request)
        if self.mode == 'error':
            raise RuntimeError('injected provider failure')
        if self.mode == 'invalid':
            return '{"order":true}'
        if self.mode == 'loop' or (self.mode == 'tool' and not ctx['tool_results']):
            return json.dumps({'tool': 'demand_match', 'args': {}})
        q = ctx['observation']['demand'] if self.mode == 'direct' else ctx['tool_results'][-1]['result']['order']
        return json.dumps({'order': min(ctx['order_cap'], q)})
