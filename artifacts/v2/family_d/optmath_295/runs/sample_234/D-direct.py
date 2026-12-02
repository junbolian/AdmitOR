import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    population = params["population"]
    tower_cost = params["tower_cost"]
    budget = params["budget"]

    coverage = [
        [1, 4, 7, 8, 9, 13, 15, 16],
        [7, 9, 11, 12, 13, 14, 15, 16],
        [1, 2, 4, 5, 7, 9, 10, 11, 14, 17],
        [1, 3, 4, 7, 8, 13, 14, 17],
        [5, 6, 7, 9, 10, 13, 16, 17],
        [0, 1, 3, 4, 9, 10, 12, 14, 17],
        [0, 3, 4, 5, 6, 9, 10, 12, 14, 15, 16, 17],
        [3, 4, 5, 6, 7, 8, 11, 13, 14],
        [0, 3, 4, 5, 6, 7, 8, 10, 11, 14, 15],
        [1, 2, 3, 4, 7, 8, 10, 11, 12, 15, 16, 17],
        [2, 8, 10, 15, 16],
        [0, 2, 3, 5, 12, 13, 14, 15, 17],
        [2, 4, 5, 7, 8, 10, 12, 14, 17],
        [2, 5, 7, 8, 9, 15, 16],
        [1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 15],
        [0, 1, 3, 4, 6, 7, 8, 9, 10, 13, 15, 16, 17],
        [0, 2, 3, 4, 9, 10, 12, 13, 14, 17],
        [0, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15],
        [2, 4, 5, 7, 9, 10, 11, 12, 16, 17],
        [0, 2, 5, 6, 8, 9, 12, 13, 15, 16, 17],
        [1, 2, 4, 5, 8, 10, 13, 14, 16],
        [0, 1, 3, 4, 7, 10, 12, 14, 17],
        [4, 5, 7, 9, 11, 14, 15, 16],
        [4, 11, 14, 16],
        [9, 11, 17],
    ]

    areas = range(25)
    towers = range(18)

    model = pyo.ConcreteModel()
    model.build = pyo.Var(towers, domain=pyo.Binary)
    model.covered = pyo.Var(areas, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(population[a] * mdl.covered[a] for a in areas)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def budget_rule(mdl):
        return sum(tower_cost[t] * mdl.build[t] for t in towers) <= budget

    model.budget_con = pyo.Constraint(rule=budget_rule)

    def cover_rule(mdl, a):
        return mdl.covered[a] <= sum(mdl.build[t] for t in coverage[a])

    model.cover_con = pyo.Constraint(areas, rule=cover_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}