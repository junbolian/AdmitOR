import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    tower_cost = params["tower_cost"]
    budget = params["budget"]
    population = params["population"]

    model = pyo.ConcreteModel()
    towers = range(9)
    regions = range(11)

    model.build = pyo.Var(towers, domain=pyo.Binary)
    model.cover = pyo.Var(regions, domain=pyo.Binary)

    coverage = {
        0: [4, 5, 6, 8],
        1: [1, 2, 3, 4, 5, 7],
        2: [3, 5, 7],
        3: [1, 3, 4, 5, 6],
        4: [0, 3, 4, 7],
        5: [5, 7, 8],
        6: [1, 3, 6, 8],
        7: [6, 7],
        8: [3],
        9: [0, 2, 3, 4, 5, 8],
        10: [1, 2, 4, 6, 7, 8],
    }

    def cover_rule(mdl, r):
        return mdl.cover[r] <= sum(mdl.build[t] for t in coverage[r])

    model.cover_con = pyo.Constraint(regions, rule=cover_rule)

    def budget_rule(mdl):
        return sum(tower_cost[t] * mdl.build[t] for t in towers) <= budget

    model.budget_con = pyo.Constraint(rule=budget_rule)

    def obj_rule(mdl):
        return sum(population[r] * mdl.cover[r] for r in regions)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}