"""Versioned direct-decision prompts, independent of provider transport."""
import json
import hashlib

PROMPT_ID = 'direct-local-v1'
SYSTEM = (
    'You are a local inventory controller in a four-tier periodic-review supply chain. '
    'The observation is after receipts and FIFO fulfillment, before replenishment. '
    'Inventory position = stock - backlog + outstanding orders. '
    'Holding cost is 0.5 per unit-week; backlog cost is 1 per unit-week. '
    'Nominal shipment delay is 2 weeks; upstream order information delay is 1 week '
    '(factory replenishment has no order information delay). Actual delivery may be disrupted. '
    'Use only your local observation and past local demand; no future demand or global state is supplied. '
    'Balance immediate service and long-run inventory/backlog cost. '
    'Return exactly one JSON object {"order": integer} between zero and order_cap, inclusive. '
    'No tools, explanations, markdown or extra fields.'
)

def messages(request):
    ctx = json.loads(request)
    local = {k:ctx[k] for k in ('week','observation','demand_history','order_cap')}
    return [{'role':'system','content':SYSTEM},
            {'role':'user','content':json.dumps(local,sort_keys=True,allow_nan=False)}]

def fingerprint():
    return hashlib.sha256(SYSTEM.encode()).hexdigest()
