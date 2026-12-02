import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    costs = params["activation_costs"]
    coverage = params["coverage_matrix"]
    n_teams = len(costs)
    n_areas = len(coverage)
    model = pyo.ConcreteModel()
    model.teams = pyo.RangeSet(0, n_teams - 1)
    model.areas = pyo.RangeSet(0, n_areas - 1)
    model.x = pyo.Var(model.teams, domain=pyo.Binary)

    def cover_rule(mdl, a):
        return sum(coverage[a][t] * mdl.x[t] for t in mdl.teams) >= 1

    model.cover = pyo.Constraint(model.areas, rule=cover_rule)

    def obj_rule(mdl):
        return sum(costs[t] * mdl.x[t] for t in mdl.teams)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}