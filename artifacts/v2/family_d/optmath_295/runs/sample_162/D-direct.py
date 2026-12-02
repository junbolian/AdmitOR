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

    model.y = pyo.Var(months, factories, domain=pyo.Binary)
    model.x = pyo.Var(months, factories, domain=pyo.NonNegativeReals)

    def obj_rule(model):
        return sum(
            fixed_cost[f] * model.y[mo, f] + variable_cost[f] * model.x[mo, f]
            for mo in months
            for f in factories
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_prod_rule(model, mo, f):
        return model.x[mo, f] >= min_production[f] * model.y[mo, f]

    model.min_prod = pyo.Constraint(months, factories, rule=min_prod_rule)

    def max_prod_rule(model, mo, f):
        return model.x[mo, f] <= max_production[f] * model.y[mo, f]

    model.max_prod = pyo.Constraint(months, factories, rule=max_prod_rule)

    def demand_rule(model, mo):
        return sum(model.x[mo, f] for f in factories) >= demand[mo]

    model.demand_con = pyo.Constraint(months, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}