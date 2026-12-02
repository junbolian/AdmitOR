import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    population = params["population"]
    tower_cost = params["tower_cost"]
    budget = params["budget"]

    model = pyo.ConcreteModel()
    areas = range(9)
    towers = range(9)

    model.x = pyo.Var(towers, within=pyo.Binary)
    model.y = pyo.Var(areas, within=pyo.Binary)

    coverage = [
        [2, 4, 5, 6, 7],
        [0, 1, 6, 8],
        [1, 6, 8],
        [1, 2, 6, 7],
        [0, 2, 3, 6, 7, 8],
        [0, 1, 2, 6, 7],
        [0, 1, 2, 4],
        [1, 2, 4, 5, 6],
        [0, 1, 3, 4, 5, 8],
    ]

    model.obj = pyo.Objective(
        expr=sum(population[a] * model.y[a] for a in areas),
        sense=pyo.maximize,
    )

    model.budget_con = pyo.Constraint(
        expr=sum(tower_cost[t] * model.x[t] for t in towers) <= budget
    )

    def cover_rule(mdl, a):
        return mdl.y[a] <= sum(mdl.x[t] for t in coverage[a])

    model.cover_con = pyo.Constraint(areas, rule=cover_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}