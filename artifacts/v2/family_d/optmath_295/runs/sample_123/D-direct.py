import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    populations = params["populations"]
    tower_costs = params["tower_costs"]
    budget = params["budget"]

    model = pyo.ConcreteModel()
    model.R = pyo.RangeSet(0, 9)
    model.T = pyo.RangeSet(0, 6)

    model.build = pyo.Var(model.T, domain=pyo.Binary)
    model.covered = pyo.Var(model.R, domain=pyo.Binary)

    coverage = {
        0: [0, 3, 5, 6],
        1: [2, 3, 4, 6],
        2: [0, 1, 4, 5, 6],
        3: [0, 3, 4],
        4: [0, 3, 4],
        5: [1, 2, 3],
        6: [1, 2, 3, 4],
        7: [1, 2, 3, 4, 5, 6],
        8: [0, 1, 2, 4, 5],
        9: [1, 4, 6],
    }

    model.obj = pyo.Objective(
        expr=sum(populations[r] * model.covered[r] for r in model.R),
        sense=pyo.maximize,
    )

    model.budget_con = pyo.Constraint(
        expr=sum(tower_costs[t] * model.build[t] for t in model.T) <= budget
    )

    def cover_rule(mdl, r):
        return mdl.covered[r] <= sum(mdl.build[t] for t in coverage[r])

    model.cover_con = pyo.Constraint(model.R, rule=cover_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}