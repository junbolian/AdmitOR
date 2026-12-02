import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    model = pyo.ConcreteModel()
    months = range(4)
    factories = range(4)

    model.operate = pyo.Var(months, factories, domain=pyo.Binary)
    model.production = pyo.Var(months, factories, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            fixed_cost[fac] * mdl.operate[mon, fac] + variable_cost[fac] * mdl.production[mon, fac]
            for mon in months for fac in factories
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_prod_rule(mdl, mon, fac):
        return mdl.production[mon, fac] >= min_production[fac] * mdl.operate[mon, fac]
    model.min_prod = pyo.Constraint(months, factories, rule=min_prod_rule)

    def max_prod_rule(mdl, mon, fac):
        return mdl.production[mon, fac] <= max_production[fac] * mdl.operate[mon, fac]
    model.max_prod = pyo.Constraint(months, factories, rule=max_prod_rule)

    def demand_rule(mdl, mon):
        return sum(mdl.production[mon, fac] for fac in factories) >= demand[mon]
    model.demand_con = pyo.Constraint(months, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}