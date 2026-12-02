import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    model = pyo.ConcreteModel()
    F = range(6)
    M = range(6)

    model.operate = pyo.Var(F, M, domain=pyo.Binary)
    model.produce = pyo.Var(F, M, domain=pyo.NonNegativeReals)

    def total_cost(m):
        return sum(
            fixed_cost[f] * m.operate[f, t] + variable_cost[f] * m.produce[f, t]
            for f in F for t in M
        )
    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def min_prod(m, f, t):
        return m.produce[f, t] >= min_production[f] * m.operate[f, t]
    model.min_prod_con = pyo.Constraint(F, M, rule=min_prod)

    def max_prod(m, f, t):
        return m.produce[f, t] <= max_production[f] * m.operate[f, t]
    model.max_prod_con = pyo.Constraint(F, M, rule=max_prod)

    def meet_demand(m, t):
        return sum(m.produce[f, t] for f in F) >= demand[t]
    model.demand_con = pyo.Constraint(M, rule=meet_demand)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}