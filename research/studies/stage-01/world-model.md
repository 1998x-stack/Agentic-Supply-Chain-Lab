> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# Phase 1: world model specification

## State and topology

Retailer (0), wholesaler (1), distributor (2), factory (3). Goods flow downstream; orders flow upstream. Each node has nonnegative stock I, backlog B, outstanding purchase orders O, and a shipment queue. The first three nodes also have an outgoing order queue. The factory obtains goods from an unlimited external production source.

Defaults: 12 on-hand units per node, initial demand 4 per week, order delay D=1 week, shipment delay L=2 weeks, holding cost 0.5 per unit-week, backlog penalty 1 per unit-week. Queues start at steady-state demand, including orders in transit. Time is discrete, not a real-time ERP system.

## Period transition

1. Receive previously scheduled shipments and downstream orders; retailer receives exogenous demand.
2. Fulfill existing backlog first, then current incoming orders, limited by on-hand stock. Dispatch upstream shipments into downstream transport queues.
3. Provide each policy a frozen local observation AFTER fulfillment and BEFORE new replenishment decisions.
4. Validate nonnegative integer decisions; place orders in the order queues, or schedule external factory production.
5. Update state, charge end-of-week costs, check invariants, return node-level trace.

An order at week t becomes visible to its supplier at t+D. A shipment dispatched at t arrives at t+L. No instantaneous propagation through multiple tiers. The factory has shipment delay L but no order-information delay to its external source.

## Equations

Available stock A = previous I + receipts.
Total owed R = previous B + incoming demand.
Shipment S = min(A,R).
I' = A - S; B' = R - S.
O' = O - receipts + new order.
Inventory position IP = I - B + O.

For every non-factory node, outstanding orders must equal in-transit goods + orders in the information queue + supplier backlog. For the factory, outstanding orders equal scheduled external shipments. These are runtime checks.

## Policies

- fixed: order initial demand each period.
- demand_match: order current incoming demand.
- base_stock: max(0, initial stock + initial outstanding - current inventory position).
- reactive: order max(0, round(current incoming demand + 0.5*(initial stock - stock + backlog))). This is an illustrative pipeline-blind feedback rule, not a calibrated behavioral model.

The constant-target base-stock and demand-match policies are intentionally equivalent here from the steady-state initial position under unconstrained nonnegative replenishment. This is a useful sanity check, not evidence of two independent algorithms outperforming others.

## Evaluation

The default demand scenarios are steady (4), step (4 for four weeks then 8), and discrete uniform random (2 to 10). Random scenarios are paired by seed (42–71); deterministic scenarios run once per policy. Each episode spans 25 weeks.

Total cost sums end-of-period holding and backlog costs for all nodes. Retail immediate fill counts only current demand met in its arrival period, excluding fulfillment of older backlog. Factory bullwhip is factory order population variance divided by exogenous retail demand population variance; undefined for zero demand variance. Report mean of defined ratios. Terminal backlog is summed across nodes; this is diagnostic and not a count of unique end-customer orders.

## Limitations and next experiments

Finite horizon and initial inventory can favor inventory-depleting policies. There is no terminal value, disposal cost, capacity constraint, external purchase cost or stochastic lead time. High fill rate alone can conceal excessive inventory. The benchmark is an illustrative implementation, not a numerical reproduction of Sterman or Lee et al. Next: dynamic base-stock targets, moving-average forecasts, terminal-cost sensitivity, capacity limits, paired uncertainty estimates, and a fully specified rolling-horizon optimization baseline.

## Reading

- Lee, Padmanabhan and Whang (1997), Information Distortion in a Supply Chain: The Bullwhip Effect: https://doi.org/10.1287/mnsc.43.4.546
- MIT Sloan Beer Game: https://mitsloan.mit.edu/teaching-resources-library/mit-sloan-beer-game-online
- Stockpyl reference library: https://github.com/LarrySnyder/stockpyl
