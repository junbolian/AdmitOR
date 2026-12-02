import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_capacity = params["arc_capacity"]
    arc_cost = params["arc_cost"]
    commodity_demand = params["commodity_demand"]
    num_nodes = params["num_nodes"]
    num_arcs = params["num_arcs"]
    num_commodities = params["num_commodities"]

    arcs = [
        (0, 1), (1, 0), (0, 4), (4, 0), (1, 2), (2, 1), (1, 5), (5, 1),
        (2, 3), (3, 2), (2, 6), (6, 2), (3, 4), (4, 3), (3, 9), (9, 3),
        (4, 5), (5, 4), (4, 6), (6, 4), (5, 6), (6, 5), (5, 7), (7, 5),
        (6, 7), (7, 6), (7, 8), (8, 7), (8, 9), (9, 8),
    ]
    sources = [1, 0]
    sinks = [7, 4]

    out_arcs = {i: [] for i in range(num_nodes)}
    in_arcs = {i: [] for i in range(num_nodes)}
    for a_idx, (u, v) in enumerate(arcs):
        out_arcs[u].append(a_idx)
        in_arcs[v].append(a_idx)

    model = pyo.ConcreteModel()
    model.nodes = pyo.RangeSet(0, num_nodes - 1)
    model.arcs = pyo.RangeSet(0, num_arcs - 1)
    model.commodities = pyo.RangeSet(0, num_commodities - 1)

    model.flow = pyo.Var(model.commodities, model.arcs, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            arc_cost[a] * mdl.flow[k, a]
            for k in mdl.commodities
            for a in mdl.arcs
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mdl, a):
        return sum(mdl.flow[k, a] for k in mdl.commodities) <= arc_capacity[a]

    model.capacity = pyo.Constraint(model.arcs, rule=cap_rule)

    def balance_rule(mdl, k, i):
        outflow = sum(mdl.flow[k, a] for a in out_arcs[i])
        inflow = sum(mdl.flow[k, a] for a in in_arcs[i])
        if i == sources[k]:
            return outflow - inflow == commodity_demand[k]
        if i == sinks[k]:
            return inflow - outflow == commodity_demand[k]
        return outflow - inflow == 0

    model.balance = pyo.Constraint(model.commodities, model.nodes, rule=balance_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}