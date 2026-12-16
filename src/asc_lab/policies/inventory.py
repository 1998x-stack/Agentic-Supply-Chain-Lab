"""Causal, local inventory policies for the unchanged Beer Game environment."""
from collections import deque
from dataclasses import dataclass
from math import isfinite, sqrt
from statistics import mean
from asc_lab.environments.beer_game import Config, ROLES, POLICIES

@dataclass(frozen=True)
class AdaptiveConfig:
    method: str = 'ma'
    window: int = 4
    alpha: float = 0.3
    gain: float = 1.0
    buffer: float = 12.0
    z: float = 0.0

    def __post_init__(self):
        if self.method not in ('ma', 'ses') or type(self.window) is not int or self.window < 1:
            raise ValueError('invalid forecasting method or window')
        if not all(isfinite(x) for x in (self.alpha, self.gain, self.buffer, self.z)):
            raise ValueError('nonfinite policy parameter')
        if not 0 < self.alpha <= 1 or not 0 < self.gain <= 1 or min(self.buffer, self.z) < 0:
            raise ValueError('invalid gain, alpha or safety buffer')

class AdaptivePolicy:
    def __init__(self, spec, env, role):
        self.spec = spec
        self.role = role
        self.lead = env.ship_delay + (0 if role == 'factory' else env.order_delay)
        self.history = deque([env.initial_demand]*spec.window, maxlen=spec.window)
        self.errors = deque(maxlen=spec.window)
        self.forecast = float(env.initial_demand)
        self.last = None

    def __call__(self, o):
        if o.role != self.role:
            raise ValueError('policy must be local to its own node')
        p = self.spec
        error = o.demand - self.forecast  # forecast made before current observation
        self.errors.append(error*error)
        self.history.append(o.demand)
        self.forecast = mean(self.history) if p.method == 'ma' else (1-p.alpha)*self.forecast+p.alpha*o.demand
        rmse = sqrt(mean(self.errors))
        safety = p.buffer + p.z*sqrt(self.lead)*rmse
        target = self.lead*self.forecast + safety
        raw = (1-p.gain)*self.forecast + p.gain*(target-o.position)
        order = max(0, round(raw))
        self.last = dict(forecast=self.forecast, forecast_error=error, safety=safety, target=target, position=o.position, order=order)
        return order

def make_policies(spec, env=Config()):
    """Fresh independent policy state for each role and episode."""
    if isinstance(spec, str):
        return [POLICIES[spec]]*len(ROLES)
    return [AdaptivePolicy(spec, env, role) for role in ROLES]
