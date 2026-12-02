import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    route_cost = params["route_cost"]
    route_min = params["route_min"]
    route_max = params["route_max"]
    arcs = [
        (0, 1), (0, 2), (0, 5),
        (1, 0), (1, 2), (1, 5),
        (2, 1), (2, 3), (2, 5),
        (3, 0), (3, 1), (3, 2), (3, 4),
        (4, 3), (4, 5),
        (5, 0), (5, 2), (5, 4),
    ]
    model = pyo.ConcreteModel()
    R = range(len(arcs))
    model.x = pyo.Var(
        R,
        domain=pyo.NonNegativeReals,
        bounds=lambda m, i: (route_min[i], route_max[i]),
    )

    def balance_rule(m, w):
        inflow = sum(m.x[i] for i, (u, v) in enumerate(arcs) if v == w)
        outflow = sum(m.x[i] for i, (u, v) in enumerate(arcs) if u == w)
        return inflow == outflow

    model.balance = pyo.Constraint(range(6), rule=balance_rule)
    model.obj = pyo.Objective(
        expr=sum(route_cost[i] * model.x[i] for i in R),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}