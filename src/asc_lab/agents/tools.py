"""Allowlisted, read-only tools scoped to the current local observation."""
from statistics import mean


class ToolRegistry:
    names = ('demand_match', 'inventory_position', 'mean_demand')

    def call(self, name, args, observation, history, cap):
        if name not in self.names or not isinstance(args, dict) or args:
            raise ValueError('unknown tool or invalid arguments')
        if name == 'demand_match':
            return {'order': min(cap, observation.demand)}
        if name == 'inventory_position':
            return {'position': observation.position}
        return {'forecast': mean([*history, observation.demand])}
