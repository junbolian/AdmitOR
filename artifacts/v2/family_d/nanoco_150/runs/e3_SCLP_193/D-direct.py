import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    opening_cost = params["opening_cost"]
    coverage_radius = params["coverage_radius"]
    distance_matrix = params["distance_matrix"]

    zones = range(21)
    sites = range(15)

    model = pyo.ConcreteModel()
    model.y = pyo.Var(sites, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(opening_cost[j] * model.y[j] for j in sites),
        sense=pyo.minimize,
    )

    model.cover = pyo.ConstraintList()
    for i in zones:
        covering = [j for j in sites if distance_matrix[i][j] <= coverage_radius]
        model.cover.add(sum(model.y[j] for j in covering) >= 1)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}