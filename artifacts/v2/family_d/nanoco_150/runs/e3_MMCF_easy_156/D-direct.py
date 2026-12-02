import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacities = params["capacities"]
    unit_costs = params["unit_costs"]
    demands = params["demands"]

    arc_list = [
        (0, 1), (1, 0), (0, 4), (4, 0), (1, 2), (2, 1), (1, 5), (5, 1),
        (2, 3), (3, 2), (2, 6), (6, 2), (3, 4), (4, 3), (3, 9), (9, 3),
        (4, 5), (5, 4), (4, 6), (6, 4), (5, 6), (6, 5), (5, 7), (7, 5),
        (6, 7), (7, 6), (7, 8), (8, 7), (8, 9), (9, 8),
    ]
    arc_set = set(arc_list)
    cap = {arc_list[i]: capacities[i] for i in range(len(arc_list))}
    _costs = {arc_list[i]: unit_costs[i] for i in range(len(arc_list))}

    nodes = list(range(10))
    commodities = [0, 1]
    origins = {0: 1, 1: 0}
    dests = {0: 7, 1: 4}

    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=arc_list, dimen=2)
    model.K = pyo.Set(initialize=commodities)
    model.N = pyo.Set(initialize=nodes)

    model.f = pyo.Var(model.K, model.arcs, domain=pyo.NonNegativeReals)
    model.z = pyo.Var(domain=pyo.NonNegativeReals)

    def cong_rule(mdl, i, j):
        return sum(mdl.f[k, i, j] for k in mdl.K) <= mdl.z * cap[(i, j)]

    model.cong = pyo.Constraint(model.arcs, rule=cong_rule)

    def balance_rule(mdl, k, n):
        inflow = sum(mdl.f[k, i, n] for i in nodes if (i, n) in arc_set)
        outflow = sum(mdl.f[k, n, j] for j in nodes if (n, j) in arc_set)
        if n == origins[k]:
            return outflow - inflow == demands[k]
        if n == dests[k]:
            return inflow - outflow == demands[k]
        return inflow - outflow == 0

    model.balance = pyo.Constraint(model.K, model.N, rule=balance_rule)
    model.obj = pyo.Objective(expr=model.z, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}