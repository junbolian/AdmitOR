import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_capacity = params["arc_capacity"]
    arc_cost = params["arc_cost"]
    dem = {1: params["commodity1_demand"], 2: params["commodity2_demand"]}
    src = {1: 1, 2: 7}
    snk = {1: 4, 2: 9}
    arcs = [
        (0, 1), (1, 0), (0, 4), (4, 0),
        (1, 2), (2, 1), (1, 3), (3, 1),
        (1, 5), (5, 1), (1, 6), (6, 1),
        (2, 3), (3, 2), (3, 4), (4, 3),
        (4, 5), (5, 4), (5, 6), (6, 5),
        (5, 9), (9, 5), (6, 7), (7, 6),
        (7, 8), (8, 7), (7, 9), (9, 7),
        (8, 9), (9, 8),
    ]
    model = pyo.ConcreteModel()
    model.A = pyo.RangeSet(0, len(arcs) - 1)
    model.K = pyo.Set(initialize=[1, 2])
    model.N = pyo.RangeSet(0, 9)
    model.flow = pyo.Var(model.K, model.A, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(arc_cost[a] * mdl.flow[k, a] for k in mdl.K for a in mdl.A)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mdl, a):
        return sum(mdl.flow[k, a] for k in mdl.K) <= arc_capacity[a]
    model.capacity = pyo.Constraint(model.A, rule=cap_rule)

    def bal_rule(mdl, k, n):
        outflow = sum(mdl.flow[k, a] for a in mdl.A if arcs[a][0] == n)
        inflow = sum(mdl.flow[k, a] for a in mdl.A if arcs[a][1] == n)
        net = outflow - inflow
        if n == src[k]:
            return net == dem[k]
        elif n == snk[k]:
            return net == -dem[k]
        else:
            return net == 0
    model.balance = pyo.Constraint(model.K, model.N, rule=bal_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}