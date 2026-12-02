import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost_matrix"]
    n = len(cost)
    model = pyo.ConcreteModel()
    model.teams = pyo.RangeSet(0, n - 1)
    model.sites = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.teams, model.sites, within=pyo.Binary)
    model.T = pyo.Var(within=pyo.NonNegativeReals)

    model.obj = pyo.Objective(expr=model.T, sense=pyo.minimize)

    def team_rule(m, i):
        return sum(m.x[i, j] for j in m.sites) == 1
    model.team_con = pyo.Constraint(model.teams, rule=team_rule)

    def site_rule(m, j):
        return sum(m.x[i, j] for i in m.teams) == 1
    model.site_con = pyo.Constraint(model.sites, rule=site_rule)

    def bottleneck_rule(m, i, j):
        return cost[i][j] * m.x[i, j] <= m.T
    model.bottleneck_con = pyo.Constraint(model.teams, model.sites, rule=bottleneck_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}