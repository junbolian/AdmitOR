import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    consultant_capacity = params["consultant_capacity"]
    project_requirement = params["project_requirement"]
    cost = params["cost"]
    assignment_capacity = params["assignment_capacity"]

    model = pyo.ConcreteModel()
    model.C = pyo.RangeSet(0, 3)
    model.P = pyo.RangeSet(0, 4)

    model.hours = pyo.Var(model.C, model.P, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(cost[i][j] * mdl.hours[i, j] for i in mdl.C for j in mdl.P)

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def consultant_limit(mdl, i):
        return sum(mdl.hours[i, j] for j in mdl.P) <= consultant_capacity[i]

    model.consultant_limit = pyo.Constraint(model.C, rule=consultant_limit)

    def project_meet(mdl, j):
        return sum(mdl.hours[i, j] for i in mdl.C) == project_requirement[j]

    model.project_meet = pyo.Constraint(model.P, rule=project_meet)

    def pair_limit(mdl, i, j):
        return mdl.hours[i, j] <= assignment_capacity[i][j]

    model.pair_limit = pyo.Constraint(model.C, model.P, rule=pair_limit)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}