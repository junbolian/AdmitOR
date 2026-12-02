import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    activation_cost = params["activation_cost"]
    production_cost = params["production_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    factories = range(4)
    months = range(4)

    model = pyo.ConcreteModel()

    model.activate_flag = pyo.Var(factories, months, domain=pyo.Binary)
    model.produce = pyo.Var(factories, months, domain=pyo.NonNegativeReals)

    def total_cost(mdl):
        return sum(
            activation_cost[f] * mdl.activate_flag[f, t]
            + production_cost[f] * mdl.produce[f, t]
            for f in factories
            for t in months
        )

    model.total_cost = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def min_prod_limit(mdl, f, t):
        return mdl.produce[f, t] >= min_production[f] * mdl.activate_flag[f, t]

    model.min_prod_limit = pyo.Constraint(factories, months, rule=min_prod_limit)

    def max_prod_limit(mdl, f, t):
        return mdl.produce[f, t] <= max_production[f] * mdl.activate_flag[f, t]

    model.max_prod_limit = pyo.Constraint(factories, months, rule=max_prod_limit)

    def meet_demand(mdl, t):
        return sum(mdl.produce[f, t] for f in factories) >= demand[t]

    model.meet_demand = pyo.Constraint(months, rule=meet_demand)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}

    return {"objective": obj_val, "status": "optimal"}