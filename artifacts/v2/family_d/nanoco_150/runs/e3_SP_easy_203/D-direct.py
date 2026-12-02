import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_costs = params["arc_costs"]
    arc_capacities = params["arc_capacities"]
    source_supply = params["source_supply"]
    sink_supply = params["sink_supply"]
    params["node_coordinates"]

    arcs = [
        (0, 1), (0, 2), (0, 3), (0, 6), (0, 7),
        (1, 2), (1, 5), (1, 7),
        (2, 3), (2, 5), (2, 6),
        (3, 4), (3, 5),
        (4, 5), (4, 6), (4, 7),
        (5, 6), (5, 7),
        (6, 7),
    ]
    supplies = [0] * 8
    supplies[0] = source_supply
    supplies[7] = sink_supply

    model = pyo.ConcreteModel()
    model.A = pyo.RangeSet(0, len(arcs) - 1)
    model.N = pyo.Set(initialize=range(8))
    model.flow = pyo.Var(model.A, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(arc_costs[a] * mdl.flow[a] for a in mdl.A)

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mdl, a):
        return mdl.flow[a] <= arc_capacities[a]

    model.capacity = pyo.Constraint(model.A, rule=cap_rule)

    def balance_rule(mdl, n):
        out_flow = sum(mdl.flow[a] for a in mdl.A if arcs[a][0] == n)
        in_flow = sum(mdl.flow[a] for a in mdl.A if arcs[a][1] == n)
        return out_flow - in_flow == supplies[n]

    model.balance = pyo.Constraint(model.N, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}