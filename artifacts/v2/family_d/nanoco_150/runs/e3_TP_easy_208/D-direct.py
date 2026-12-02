import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    capacity = params["capacity"]
    unit_cost = params["unit_cost"]
    coords_x = params["coords_x"]
    coords_y = params["coords_y"]

    arcs = [
        (0, 3), (0, 4), (0, 5), (0, 6),
        (1, 3), (1, 4), (1, 5), (1, 6),
        (2, 3), (2, 4), (2, 5), (2, 6),
    ]

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(
        range(12),
        domain=pyo.NonNegativeReals,
        bounds=lambda mm, i: (0, capacity[i]),
    )

    def obj_rule(mm):
        return sum(unit_cost[i] * mm.flow[i] for i in range(12))

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(mm, n):
        outflow = sum(mm.flow[i] for i in range(12) if arcs[i][0] == n)
        inflow = sum(mm.flow[i] for i in range(12) if arcs[i][1] == n)
        return outflow - inflow == supply[n]

    model.balance = pyo.Constraint(range(7), rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}