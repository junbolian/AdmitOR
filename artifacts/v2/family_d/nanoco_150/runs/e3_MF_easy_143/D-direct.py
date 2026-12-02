import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    cost = params["cost"]
    arcs = [
        (0, 1), (0, 2), (0, 3), (0, 7),
        (1, 2), (1, 5),
        (2, 3), (2, 5), (2, 6),
        (3, 4), (3, 5),
        (4, 5), (4, 6), (4, 7),
        (5, 6), (5, 7),
        (6, 7),
    ]
    cap = {arcs[k]: capacity[k] for k in range(len(arcs))}
    _costs = {arcs[k]: cost[k] for k in range(len(arcs))}
    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=arcs, dimen=2)
    model.flow = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)
    def capacity_rule(mod, i, j):
        return mod.flow[i, j] <= cap[(i, j)]
    model.cap_con = pyo.Constraint(model.arcs, rule=capacity_rule)
    intermediates = [1, 2, 3, 4, 5, 6]
    def balance_rule(mod, n):
        inflow = sum(mod.flow[i, j] for (i, j) in arcs if j == n)
        outflow = sum(mod.flow[i, j] for (i, j) in arcs if i == n)
        return inflow == outflow
    model.balance = pyo.Constraint(intermediates, rule=balance_rule)
    def throughput_rule(mod):
        return sum(mod.flow[i, j] for (i, j) in arcs if i == 0)
    model.obj = pyo.Objective(rule=throughput_rule, sense=pyo.maximize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}