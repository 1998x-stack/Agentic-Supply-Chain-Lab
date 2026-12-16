"""Versioned, model-independent action contract. No provider calls yet."""
from dataclasses import asdict
from asc_lab.environments.beer_game import Observation, ROLES


def observation_payload(obs: Observation):
    return {'schema_version': '1', **asdict(obs), 'position': obs.position}


def validate_orders(payload, cap=60):
    if type(cap) is not int or cap < 0:
        raise ValueError('invalid cap')
    if not isinstance(payload, dict) or set(payload) != set(ROLES):
        raise ValueError('exactly four named node orders required')
    q = tuple(payload[r] for r in ROLES)
    if any(type(v) is not int or not 0 <= v <= cap for v in q):
        raise ValueError('orders must be integers within cap')
    return q
