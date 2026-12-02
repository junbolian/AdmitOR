import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    route_revenue = params["route_revenue"]
    airport_capacity = params["airport_capacity"]
    edges = [
        (0, 7), (0, 8), (0, 9), (1, 5), (1, 9), (2, 3), (2, 9),
        (3, 4), (3, 6), (3, 9), (4, 5), (5, 6), (5, 9), (6, 9),
        (7, 8), (7, 9), (8, 9),
    ]
    model = pyo.ConcreteModel()
    R = range(len(edges))
    model.x = pyo.Var(R, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(route_revenue[i] * model.x[i] for i in R),
        sense=pyo.maximize,
    )
    for a in range(10):
        incident = [i for i, e in enumerate(edges) if a in e]
        model.add_component(
            f"cap_{a}",
            pyo.Constraint(expr=sum(model.x[i] for i in incident) <= airport_capacity[a]),
        )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}