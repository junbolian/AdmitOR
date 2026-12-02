import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    selection_cost = params["selection_cost"]
    coverage_requirement = params["coverage_requirement"]
    model = pyo.ConcreteModel()
    locations = range(12)
    model.x = pyo.Var(locations, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(selection_cost[i] * model.x[i] for i in locations),
        sense=pyo.minimize,
    )
    coverage_sets = [
        [1, 5, 7, 9, 10, 11],
        [6, 8, 10, 11],
        [1, 4, 6, 8, 9, 11],
        [0, 1, 2, 4, 5, 9, 10, 11],
        [3, 6, 9, 10, 11],
        [0, 1, 2, 3],
        [0, 1, 2, 5, 6, 7],
        [0, 2, 4, 6, 11],
        [3, 4, 7, 8, 9],
        [4, 5, 9],
        [1, 4, 8, 11],
        [1, 2, 3, 4, 7],
        [1, 2, 5, 6],
        [6, 7],
        [1, 5, 6, 8],
        [0, 2, 5, 7, 11],
        [2, 3, 4, 5, 11],
        [3, 6, 7, 10],
        [2, 3, 5, 6, 9],
        [0, 2, 5, 7],
        [0, 2, 3, 6, 8, 9],
    ]
    model.cov = pyo.ConstraintList()
    for j, loc_set in enumerate(coverage_sets):
        model.cov.add(
            sum(model.x[i] for i in loc_set) >= coverage_requirement[j]
        )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}