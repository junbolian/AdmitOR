import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_capacities = params["arc_capacities"]
    arc_unit_costs = params["arc_unit_costs"]
    demands = params["demands"]

    arcs = [
        (0, 1), (1, 0),
        (0, 3), (3, 0),
        (0, 5), (5, 0),
        (0, 6), (6, 0),
        (0, 7), (7, 0),
        (1, 2), (2, 1),
        (1, 5), (5, 1),
        (1, 6), (6, 1),
        (2, 3), (3, 2),
        (2, 6), (6, 2),
        (3, 4), (4, 3),
        (4, 5), (5, 4),
        (4, 6), (6, 4),
        (4, 7), (7, 4),
        (5, 6), (6, 5),
        (5, 7), (7, 5),
        (6, 7), (7, 6),
    ]
    sources = [3, 1]
    sinks = [7, 5]
    num_nodes = 8
    num_commodities = 2
    num_arcs = len(arcs)

    model = pyo.ConcreteModel()
    model.commodities = pyo.RangeSet(0, num_commodities - 1)
    model.nodes = pyo.RangeSet(0, num_nodes - 1)
    model.arc_idx = pyo.RangeSet(0, num_arcs - 1)

    model.flow = pyo.Var(model.commodities, model.arc_idx, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            arc_unit_costs[a] * sum(mdl.flow[c, a] for c in mdl.commodities)
            for a in mdl.arc_idx
        )

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mdl, a):
        return sum(mdl.flow[c, a] for c in mdl.commodities) <= arc_capacities[a]

    model.capacity_con = pyo.Constraint(model.arc_idx, rule=cap_rule)

    def balance_rule(mdl, c, n):
        outflow = sum(mdl.flow[c, a] for a in mdl.arc_idx if arcs[a][0] == n)
        inflow = sum(mdl.flow[c, a] for a in mdl.arc_idx if arcs[a][1] == n)
        net = outflow - inflow
        if n == sources[c]:
            return net == demands[c]
        if n == sinks[c]:
            return net == -demands[c]
        return net == 0

    model.balance_con = pyo.Constraint(model.commodities, model.nodes, rule=balance_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}