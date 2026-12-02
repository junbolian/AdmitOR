import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    costs = params["program_costs"]
    coverage = [
        [0, 1, 3, 5, 8, 9, 12, 13, 14, 16],
        [3, 4, 6, 7, 12, 16],
        [3, 4, 6, 7, 9, 10, 11, 14, 15, 16],
        [4, 5, 6, 10, 12, 15, 16],
        [1, 2, 3, 5, 7, 8, 9, 15],
        [1, 2, 3, 6, 10, 16],
        [3, 4, 8, 12, 16],
        [0, 3, 5, 6, 7, 9, 11, 12, 14, 16],
        [0, 6, 7, 11, 14, 15],
        [1, 2, 3, 4, 5, 8, 12, 15],
        [2, 6, 8, 10, 13, 14],
        [4, 6, 9, 11, 13],
        [0, 2, 4, 8, 9, 10, 12],
        [1, 6, 7, 12, 13, 14, 15],
        [1, 4, 7, 12, 15],
        [1, 2, 8],
        [1, 2, 3, 4, 6, 9, 12, 15],
        [2, 5, 6, 7, 8, 14, 15],
        [6, 8, 9, 12, 13, 14],
        [1, 2, 3, 4, 5, 10, 11, 13, 16],
        [0, 1, 6, 8, 11, 13, 15],
        [2, 3, 5, 8, 10, 15],
        [1, 5, 9, 10, 13],
        [0, 2, 5, 6, 10, 11, 12, 14, 15],
        [0, 2, 6, 7, 10, 11, 14],
        [2, 4, 9, 10, 11, 15],
        [5, 6, 8, 9, 10, 11, 15],
        [2, 3, 5, 6, 10, 11],
        [2, 5, 6, 9, 12, 15, 16],
        [1, 5, 8, 9, 12, 14, 15, 16],
        [1, 5, 6, 7, 8, 10, 11, 12, 16],
        [0, 6, 8, 12, 14],
        [0, 2, 5, 8, 12, 13],
        [1, 2, 5, 12, 13, 14, 16],
        [0, 1, 2, 5, 9, 10, 11, 16],
        [3, 4, 6, 11, 12],
        [1, 7, 10, 15],
    ]
    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, 16)
    model.x = pyo.Var(model.P, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(costs[p] * model.x[p] for p in model.P), sense=pyo.minimize
    )

    def cover_rule(m, t):
        return sum(m.x[p] for p in coverage[t]) >= 1

    model.cover = pyo.Constraint(range(37), rule=cover_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "solve failed"}