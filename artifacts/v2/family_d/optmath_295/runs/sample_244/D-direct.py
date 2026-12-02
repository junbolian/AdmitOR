import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    ship_cost = params["ship_cost"]

    model = pyo.ConcreteModel()
    F = range(4)
    C = range(6)

    model.y = pyo.Var(F, domain=pyo.Binary)
    model.x = pyo.Var(F, C, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return (
            sum(fixed_cost[f] * mdl.y[f] for f in F)
            + sum(ship_cost[f][c] * mdl.x[f, c] for f in F for c in C)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(mdl, c):
        return sum(mdl.x[f, c] for f in F) == demand[c]

    model.demand_con = pyo.Constraint(C, rule=demand_rule)

    def cap_rule(mdl, f):
        return sum(mdl.x[f, c] for c in C) <= capacity[f] * mdl.y[f]

    model.cap_con = pyo.Constraint(F, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}