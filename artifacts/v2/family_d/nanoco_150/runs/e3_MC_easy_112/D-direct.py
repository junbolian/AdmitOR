import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacities = params["arc_capacities"]
    arc_list = [
        (0, 1), (0, 6), (0, 8), (1, 2), (2, 3), (2, 7), (3, 4),
        (4, 5), (4, 7), (4, 8), (5, 6), (6, 7), (6, 8), (7, 8), (8, 9)
    ]
    cap = {arc_list[k]: capacities[k] for k in range(len(arc_list))}
    model = pyo.ConcreteModel()
    model.ARCS = pyo.Set(initialize=arc_list, dimen=2)
    model.flow = pyo.Var(model.ARCS, domain=pyo.NonNegativeReals)

    def capacity_rule(mod, i, j):
        return mod.flow[i, j] <= cap[i, j]
    model.capacity = pyo.Constraint(model.ARCS, rule=capacity_rule)

    def balance_rule(mod, n):
        inflow = sum(mod.flow[i, j] for i, j in mod.ARCS if j == n)
        outflow = sum(mod.flow[i, j] for i, j in mod.ARCS if i == n)
        return inflow == outflow
    model.balance = pyo.Constraint(range(1, 9), rule=balance_rule)

    def objective_rule(mod):
        return sum(mod.flow[i, j] for i, j in mod.ARCS if i == 0)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}