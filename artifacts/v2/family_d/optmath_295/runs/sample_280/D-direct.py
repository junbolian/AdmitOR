import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    activation_cost = params["activation_cost"]
    production_cost = params["production_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]
    num_factories = params["num_factories"]
    num_months = params["num_months"]

    model = pyo.ConcreteModel()
    model.F = pyo.RangeSet(0, num_factories - 1)
    model.T = pyo.RangeSet(0, num_months - 1)

    model.run = pyo.Var(model.F, model.T, domain=pyo.Binary)
    model.produce = pyo.Var(model.F, model.T, domain=pyo.NonNegativeReals)

    def min_prod_rule(model, fac, mon):
        return model.produce[fac, mon] >= min_production[fac] * model.run[fac, mon]

    model.min_prod_con = pyo.Constraint(model.F, model.T, rule=min_prod_rule)

    def max_prod_rule(model, fac, mon):
        return model.produce[fac, mon] <= max_production[fac] * model.run[fac, mon]

    model.max_prod_con = pyo.Constraint(model.F, model.T, rule=max_prod_rule)

    def demand_rule(model, mon):
        return sum(model.produce[fac, mon] for fac in model.F) >= demand[mon]

    model.demand_con = pyo.Constraint(model.T, rule=demand_rule)

    def total_cost_rule(model):
        return sum(
            activation_cost[fac] * model.run[fac, mon]
            + production_cost[fac] * model.produce[fac, mon]
            for fac in model.F
            for mon in model.T
        )

    model.total_cost = pyo.Objective(rule=total_cost_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}

    return {"objective": obj_val, "status": "optimal"}