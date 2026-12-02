import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    F = range(5)
    M = range(4)

    model = pyo.ConcreteModel()
    model.operate = pyo.Var(F, M, domain=pyo.Binary)
    model.produce = pyo.Var(F, M, domain=pyo.NonNegativeReals)

    def total_cost(mdl):
        return sum(
            fixed_cost[f] * mdl.operate[f, t] + variable_cost[f] * mdl.produce[f, t]
            for f in F for t in M
        )
    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def min_prod_rule(mdl, f, t):
        return mdl.produce[f, t] >= min_production[f] * mdl.operate[f, t]
    model.min_prod = pyo.Constraint(F, M, rule=min_prod_rule)

    def max_prod_rule(mdl, f, t):
        return mdl.produce[f, t] <= max_production[f] * mdl.operate[f, t]
    model.max_prod = pyo.Constraint(F, M, rule=max_prod_rule)

    def demand_rule(mdl, t):
        return sum(mdl.produce[f, t] for f in F) >= demand[t]
    model.meet_demand = pyo.Constraint(M, rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}