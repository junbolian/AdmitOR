import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    populations = params["populations"]
    tower_costs = params["tower_costs"]
    budget = params["budget"]

    model = pyo.ConcreteModel()

    areas = range(24)
    towers = range(18)

    coverage = [
        [1, 2, 8, 14, 15, 17],
        [0, 3, 6, 7, 8, 9, 12],
        [0, 1, 4, 5, 7, 10, 11, 12, 16],
        [1, 2, 3, 5, 9, 12, 13, 15, 17],
        [1, 2, 3, 7, 8, 10, 11, 16],
        [1, 4, 5, 6, 8, 11, 12, 14, 16],
        [0, 2, 3, 4, 5, 7, 10, 11, 13, 14, 16],
        [1, 2, 4, 5, 7, 10, 11, 13, 14, 16, 17],
        [2, 3, 10, 13, 14, 16],
        [2, 3, 4, 5, 6, 7, 8, 10, 11, 14, 15, 17],
        [0, 1, 5, 12, 16, 17],
        [2, 3, 5, 6, 7, 10, 11, 13, 14, 15, 16, 17],
        [0, 1, 2, 7, 9, 10, 12, 14, 15, 17],
        [0, 1, 2, 3, 6, 10, 11, 14, 15, 16],
        [0, 2, 4, 7, 8, 10, 11, 14, 15, 16],
        [0, 1, 4, 5, 7, 10, 13, 15, 16, 17],
        [0, 3, 4, 8, 10, 12, 13, 14, 15],
        [3, 4, 5, 6, 8, 10, 12, 14],
        [7, 8, 9, 15],
        [0, 3, 6, 7, 8, 9, 13, 15, 17],
        [2, 4, 7, 8, 11, 12, 13, 14, 15, 16],
        [1, 5, 8, 10, 11, 12],
        [1, 2, 4, 6, 8, 12, 14, 16],
        [0, 1, 2, 5, 6, 10, 12, 13, 15, 16, 17],
    ]

    model.built = pyo.Var(towers, domain=pyo.Binary)
    model.covered = pyo.Var(areas, domain=pyo.Binary)

    def cover_rule(m, i):
        return m.covered[i] <= sum(m.built[t] for t in coverage[i])

    model.cover_con = pyo.Constraint(areas, rule=cover_rule)

    def budget_rule(m):
        return sum(tower_costs[t] * m.built[t] for t in towers) <= budget

    model.budget_con = pyo.Constraint(rule=budget_rule)

    def obj_rule(m):
        return sum(populations[i] * m.covered[i] for i in areas)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}