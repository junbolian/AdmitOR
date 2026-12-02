import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    population = params["population"]
    tower_cost = params["tower_cost"]
    budget = params["budget"]

    model = pyo.ConcreteModel()

    regions = range(11)
    towers = range(7)
    coverage = {
        0: [1, 2, 4, 5, 6],
        1: [0, 1, 3, 6],
        2: [0, 1, 2, 4],
        3: [0, 1, 2, 3, 5],
        4: [0, 1, 2, 3, 5],
        5: [0, 1, 2, 6],
        6: [3],
        7: [3, 4, 6],
        8: [0, 2],
        9: [1, 3, 4, 5],
        10: [1, 3, 5, 6],
    }

    model.build = pyo.Var(towers, domain=pyo.Binary)
    model.cover = pyo.Var(regions, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(population[r] * mdl.cover[r] for r in regions)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def budget_rule(mdl):
        return sum(tower_cost[t] * mdl.build[t] for t in towers) <= budget

    model.budget_con = pyo.Constraint(rule=budget_rule)

    def cover_rule(mdl, r):
        return mdl.cover[r] <= sum(mdl.build[t] for t in coverage[r])

    model.cover_con = pyo.Constraint(regions, rule=cover_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}