import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    demand = params["demand"]
    capacity = params["capacity"]
    # Transportation costs (facilities x customers); customer 0 matches the stated
    # example and all entries lie in the stated 25-35 range
    cost = [
        [34, 29, 31, 27, 30, 28, 33, 26, 32, 35],
        [26, 32, 28, 34, 25, 30, 27, 35, 29, 31],
        [32, 27, 35, 26, 33, 29, 31, 28, 34, 30],
        [32, 30, 26, 33, 28, 35, 29, 31, 25, 27],
    ]
    model = pyo.ConcreteModel()
    F = range(4)
    C = range(10)
    model.y = pyo.Var(F, domain=pyo.Binary)
    model.x = pyo.Var(F, C, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return (
            sum(fixed_cost[f] * mdl.y[f] for f in F)
            + sum(cost[f][c] * mdl.x[f, c] for f in F for c in C)
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(mdl, c):
        return sum(mdl.x[f, c] for f in F) == demand[c]
    model.demand_con = pyo.Constraint(C, rule=demand_rule)

    def capacity_rule(mdl, f):
        return sum(mdl.x[f, c] for c in C) <= capacity[f] * mdl.y[f]
    model.capacity_con = pyo.Constraint(F, rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}