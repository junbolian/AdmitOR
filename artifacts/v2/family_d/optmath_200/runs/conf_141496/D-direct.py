import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n_proj = int(params["num_projects"])
    n_teams = int(params["num_teams"])
    cap = float(params["team_capacity"])
    w = [float(params[f"project_workload_{i}"]) for i in range(n_proj)]
    model.projects = pyo.RangeSet(0, n_proj - 1)
    model.teams = pyo.RangeSet(0, n_teams - 1)
    model.assign = pyo.Var(model.projects, model.teams, domain=pyo.Binary)
    model.team_on = pyo.Var(model.teams, domain=pyo.Binary)

    def one_team_rule(mdl, p):
        return sum(mdl.assign[p, t] for t in mdl.teams) == 1
    model.one_team = pyo.Constraint(model.projects, rule=one_team_rule)

    def capacity_rule(mdl, t):
        return sum(w[p] * mdl.assign[p, t] for p in mdl.projects) <= cap * mdl.team_on[t]
    model.capacity = pyo.Constraint(model.teams, rule=capacity_rule)

    model.obj = pyo.Objective(expr=sum(model.team_on[t] for t in model.teams), sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}