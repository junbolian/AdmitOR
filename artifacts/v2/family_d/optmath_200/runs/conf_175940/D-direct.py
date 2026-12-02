import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    n_factories = len(fixed_cost)
    n_months = len(demand)

    model = pyo.ConcreteModel()
    model.factories = pyo.RangeSet(0, n_factories - 1)
    model.months = pyo.RangeSet(0, n_months - 1)

    model.is_open = pyo.Var(model.factories, model.months, domain=pyo.Binary)
    model.produce = pyo.Var(model.factories, model.months, domain=pyo.NonNegativeReals)

    def total_cost(mod):
        return sum(
            fixed_cost[f] * mod.is_open[f, t] + variable_cost[f] * mod.produce[f, t]
            for f in mod.factories
            for t in mod.months
        )
    model.total_cost = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def min_prod_rule(mod, f, t):
        return mod.produce[f, t] >= min_production[f] * mod.is_open[f, t]
    model.min_prod_con = pyo.Constraint(model.factories, model.months, rule=min_prod_rule)

    def max_prod_rule(mod, f, t):
        return mod.produce[f, t] <= max_production[f] * mod.is_open[f, t]
    model.max_prod_con = pyo.Constraint(model.factories, model.months, rule=max_prod_rule)

    def demand_rule(mod, t):
        return sum(mod.produce[f, t] for f in mod.factories) >= demand[t]
    model.demand_con = pyo.Constraint(model.months, rule=demand_rule)

    Highs().solve(model)

    obj_val = float(pyo.value(model.total_cost))
    return {"objective": obj_val, "status": "optimal"}