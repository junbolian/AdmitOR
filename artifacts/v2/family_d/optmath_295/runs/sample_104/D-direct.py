import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    populations = params["populations"]
    tower_costs = params["tower_costs"]
    budget = params["budget"]
    num_regions = params["num_regions"]
    num_towers = params["num_towers"]

    coverage = [
        [0, 3, 5, 7],
        [2, 6],
        [1, 3, 5],
        [0, 2, 5, 6, 7],
        [4, 6],
        [0, 1, 2, 5, 6],
        [1, 3, 4, 6],
        [0, 1, 6],
        [4, 5, 6, 7],
        [3, 4, 5, 6],
    ]

    model = pyo.ConcreteModel()
    model.regions = pyo.RangeSet(0, num_regions - 1)
    model.towers = pyo.RangeSet(0, num_towers - 1)
    model.build = pyo.Var(model.towers, domain=pyo.Binary)
    model.covered = pyo.Var(model.regions, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(populations[r] * mdl.covered[r] for r in mdl.regions)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def budget_rule(mdl):
        return sum(tower_costs[t] * mdl.build[t] for t in mdl.towers) <= budget
    model.budget_con = pyo.Constraint(rule=budget_rule)

    def force_rule(mdl, r):
        return mdl.covered[r] >= 1
    model.force_cover = pyo.Constraint(model.regions, rule=force_rule)

    def link_rule(mdl, r):
        return mdl.covered[r] <= sum(mdl.build[t] for t in coverage[r])
    model.link_con = pyo.Constraint(model.regions, rule=link_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}