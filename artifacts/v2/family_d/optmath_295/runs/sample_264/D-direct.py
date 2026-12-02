import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]
    factories = range(len(fixed_cost))
    months = range(len(demand))
    model = pyo.ConcreteModel()
    model.operate = pyo.Var(factories, months, domain=pyo.Binary)
    model.produce = pyo.Var(factories, months, domain=pyo.NonNegativeReals)
    def total_cost(mdl):
        return sum(
            fixed_cost[f] * mdl.operate[f, t] + variable_cost[f] * mdl.produce[f, t]
            for f in factories for t in months
        )
    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)
    def min_prod(mdl, f, t):
        return mdl.produce[f, t] >= min_production[f] * mdl.operate[f, t]
    model.min_prod_con = pyo.Constraint(factories, months, rule=min_prod)
    def max_prod(mdl, f, t):
        return mdl.produce[f, t] <= max_production[f] * mdl.operate[f, t]
    model.max_prod_con = pyo.Constraint(factories, months, rule=max_prod)
    def meet_demand(mdl, t):
        return sum(mdl.produce[f, t] for f in factories) >= demand[t]
    model.demand_con = pyo.Constraint(months, rule=meet_demand)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}