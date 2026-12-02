import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    costs = params["setup_cost"]
    model = pyo.ConcreteModel()
    locs = range(13)
    zones = range(21)
    coverage = [
        [0, 1, 3, 5, 6, 7, 10],
        [2, 3, 4, 5, 6, 8, 10, 12],
        [0, 2, 3, 4, 6, 7, 8, 9, 10],
        [0, 3, 7, 9, 12],
        [0, 1, 3, 5, 8, 9],
        [2, 3, 4, 5, 6, 7, 9, 12],
        [1, 3, 4, 5, 6, 8, 9, 10, 11, 12],
        [4, 7, 10, 11],
        [0, 2, 3, 6, 7, 9, 11, 12],
        [1, 3, 5, 7, 10, 11],
        [2, 3, 7, 8, 10],
        [1, 3, 4, 6, 10, 11],
        [0, 1, 2, 4, 6, 8, 9, 12],
        [0, 1, 5, 7, 8, 9, 11, 12],
        [0, 2, 4, 9],
        [0, 4, 5, 7, 12],
        [0, 1, 2, 3, 4, 5, 7, 8, 11],
        [0, 3, 5, 8, 10, 12],
        [3, 5, 7],
        [0, 1, 2, 3, 4, 10, 12],
        [1, 2, 5, 8],
    ]
    model.x = pyo.Var(locs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(costs[i] * model.x[i] for i in locs), sense=pyo.minimize
    )
    def cover_rule(mdl, z):
        return sum(mdl.x[i] for i in coverage[z]) >= 1
    model.cover = pyo.Constraint(zones, rule=cover_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}