import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    population = params["population"]
    tower_cost = params["tower_cost"]
    budget = params["budget"]

    model = pyo.ConcreteModel()

    regions = range(12)
    towers = range(9)

    model.build = pyo.Var(towers, domain=pyo.Binary)
    model.cover = pyo.Var(regions, domain=pyo.Binary)

    coverage = {
        0: [4, 6, 8],
        1: [2, 5, 7],
        2: [0, 3, 4, 5, 6, 7, 8],
        3: [0, 2, 3, 7],
        4: [0, 1, 4, 5, 7],
        5: [1, 2],
        6: [0, 1, 3, 4, 5, 6, 8],
        7: [3, 4, 6, 8],
        8: [1, 2, 3, 6, 8],
        9: [1, 5, 8],
        10: [3, 5, 6],
        11: [0, 2, 3, 4, 5, 8],
    }

    def cover_rule(mod, r):
        return mod.cover[r] <= sum(mod.build[t] for t in coverage[r])

    model.cover_con = pyo.Constraint(regions, rule=cover_rule)
    model.budget_con = pyo.Constraint(
        expr=sum(tower_cost[t] * model.build[t] for t in towers) <= budget
    )
    model.obj = pyo.Objective(
        expr=sum(population[r] * model.cover[r] for r in regions),
        sense=pyo.maximize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}