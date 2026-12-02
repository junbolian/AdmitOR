import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    logistics_cost = params["logistics_cost"]
    n_fac = 5
    n_cli = 19
    model = pyo.ConcreteModel()
    model.F = pyo.RangeSet(0, n_fac - 1)
    model.C = pyo.RangeSet(0, n_cli - 1)
    model.y = pyo.Var(model.F, domain=pyo.Binary)
    model.x = pyo.Var(model.C, model.F, domain=pyo.Binary)

    def obj_rule(mdl):
        return (
            sum(fixed_cost[j] * mdl.y[j] for j in mdl.F)
            + sum(logistics_cost[i][j] * mdl.x[i, j] for i in mdl.C for j in mdl.F)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.F) == 1

    model.assign = pyo.Constraint(model.C, rule=assign_rule)

    def cap_rule(mdl, j):
        return sum(demand[i] * mdl.x[i, j] for i in mdl.C) <= capacity[j] * mdl.y[j]

    model.cap = pyo.Constraint(model.F, rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}