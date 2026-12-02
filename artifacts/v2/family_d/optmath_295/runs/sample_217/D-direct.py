import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    teams = list(range(1, 12))
    team_cost = params["team_cost"]
    req_min_teams = params["req_min_teams"]
    coverage_sets = [
        [1, 4, 5],
        [2, 7, 8, 9, 10],
        [1, 2, 4, 5],
        [2, 3, 5, 6, 8, 9],
        [1, 11],
        [5, 6, 7, 8],
        [2, 6, 9],
        [1, 2, 3, 8, 9],
        [1, 4, 7],
        [2, 3, 7, 10],
        [3, 4, 5, 7, 8],
        [1, 4, 5, 8, 9, 10],
        [1, 3, 5, 7, 8, 9, 10],
        [1, 3, 4, 5, 6, 8, 10, 11],
        [3, 8, 9, 11],
        [2, 5, 6, 11],
        [3, 8, 11],
        [3, 4, 6, 8, 9, 10],
        [1, 4, 5, 9],
        [1, 5, 6, 10],
    ]
    model.x = pyo.Var(teams, domain=pyo.Binary)
    def objective_rule(mdl):
        return sum(team_cost[t - 1] * mdl.x[t] for t in teams)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)
    def coverage_rule(mdl, r):
        return sum(mdl.x[t] for t in coverage_sets[r]) >= req_min_teams[r]
    model.coverage = pyo.Constraint(range(len(coverage_sets)), rule=coverage_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}