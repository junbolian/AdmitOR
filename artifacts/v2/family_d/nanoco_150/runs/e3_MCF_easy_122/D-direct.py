import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4, 5]
    arcs = [(0, 2), (0, 3), (1, 2), (1, 3), (2, 4), (2, 5),
            (3, 4), (3, 5), (0, 4), (0, 5), (1, 4), (1, 5)]
    supply = {
        0: params["supply_0"],
        1: params["supply_1"],
        2: params["supply_2"],
        3: params["supply_3"],
        4: params["supply_4"],
        5: params["supply_5"],
    }
    capacity = {(i, j): params[f"capacity_{i}_{j}"] for i, j in arcs}
    cost = {(i, j): params[f"cost_{i}_{j}"] for i, j in arcs}

    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i, j):
        return mdl.flow[i, j] <= capacity[i, j]
    model.cap_con = pyo.Constraint(arcs, rule=cap_rule)

    def bal_rule(mdl, n):
        outflow = sum(mdl.flow[i, j] for i, j in arcs if i == n)
        inflow = sum(mdl.flow[i, j] for i, j in arcs if j == n)
        return outflow - inflow == supply[n]
    model.balance = pyo.Constraint(nodes, rule=bal_rule)

    def obj_rule(mdl):
        return sum(cost[i, j] * mdl.flow[i, j] for i, j in arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}