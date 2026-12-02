import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    population = params["population"]
    tower_cost = params["tower_cost"]
    budget = params["budget"]

    areas = range(22)
    towers = range(20)

    coverage = {
        0: [0, 1, 4, 5, 6, 7, 11, 12, 14, 16, 18],
        1: [0, 1, 4, 6, 7, 13, 14, 17],
        2: [6, 7, 8, 11, 12, 14, 15, 16, 18],
        3: [1, 2, 4, 5, 8, 9, 12, 13, 14, 17, 18, 19],
        4: [0, 3, 9, 10, 11, 13, 14, 17, 18, 19],
        5: [0, 1, 5, 8, 9, 11, 12, 13, 16, 17, 19],
        6: [0, 2, 3, 4, 6, 7, 9, 14, 17, 19],
        7: [0, 4, 5, 6, 10, 11, 14, 15, 18],
        8: [0, 1, 7, 8, 9, 10, 11, 12, 16, 17, 18, 19],
        9: [5, 10, 15],
        10: [0, 5, 7, 8, 9, 11, 13, 15, 16, 17, 19],
        11: [0, 1, 3, 6, 7, 8, 10, 12, 16, 17, 19],
        12: [1, 4, 8, 11, 12, 13, 14, 15, 16, 17, 18, 19],
        13: [0, 2, 4, 5, 6, 7, 9, 13, 14, 15, 16, 19],
        14: [4, 5, 6, 8, 11, 14, 15],
        15: [0, 1, 2, 8, 10, 11, 17, 19],
        16: [0, 2, 3, 4, 8, 10, 11, 13, 14, 15, 16, 18],
        17: [0, 2, 3, 4, 5, 6, 7, 8, 11, 14, 17, 18, 19],
        18: [2, 5, 8, 11, 13, 15, 16, 18],
        19: [3, 5, 6, 7, 8, 10, 11, 12, 15, 16, 18, 19],
        20: [0, 4, 8, 9, 11, 14, 16, 18, 19],
        21: [0, 4, 5, 6, 7, 9, 10, 15, 17, 18, 19],
    }

    model = pyo.ConcreteModel()
    model.y = pyo.Var(towers, domain=pyo.Binary)
    model.x = pyo.Var(areas, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(population[a] * model.x[a] for a in areas),
        sense=pyo.maximize,
    )

    def cover_rule(mdl, a):
        return mdl.x[a] <= sum(mdl.y[t] for t in coverage[a])

    model.cover = pyo.Constraint(areas, rule=cover_rule)
    model.budget_con = pyo.Constraint(
        expr=sum(tower_cost[t] * model.y[t] for t in towers) <= budget
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}