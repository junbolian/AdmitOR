import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    factories = range(6)
    months = range(5)

    model = pyo.ConcreteModel()

    model.run = pyo.Var(factories, months, domain=pyo.Binary)
    model.prod = pyo.Var(factories, months, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            fixed_cost[f] * mdl.run[f, t] + variable_cost[f] * mdl.prod[f, t]
            for f in factories
            for t in months
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_prod_rule(mdl, f, t):
        return mdl.prod[f, t] >= min_production[f] * mdl.run[f, t]

    model.min_prod_con = pyo.Constraint(factories, months, rule=min_prod_rule)

    def max_prod_rule(mdl, f, t):
        return mdl.prod[f, t] <= max_production[f] * mdl.run[f, t]

    model.max_prod_con = pyo.Constraint(factories, months, rule=max_prod_rule)

    def demand_rule(mdl, t):
        return sum(mdl.prod[f, t] for f in factories) >= demand[t]

    model.demand_con = pyo.Constraint(months, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}