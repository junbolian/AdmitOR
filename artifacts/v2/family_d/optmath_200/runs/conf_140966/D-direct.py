import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    model = pyo.ConcreteModel()
    months = range(5)
    factories = range(5)

    model.run = pyo.Var(months, factories, domain=pyo.Binary)
    model.prod = pyo.Var(months, factories, domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=sum(
            fixed_cost[f] * model.run[mo, f] + variable_cost[f] * model.prod[mo, f]
            for mo in months
            for f in factories
        ),
        sense=pyo.minimize,
    )

    def min_prod_rule(mdl, mo, f):
        return mdl.prod[mo, f] >= min_production[f] * mdl.run[mo, f]

    model.min_prod_con = pyo.Constraint(months, factories, rule=min_prod_rule)

    def max_prod_rule(mdl, mo, f):
        return mdl.prod[mo, f] <= max_production[f] * mdl.run[mo, f]

    model.max_prod_con = pyo.Constraint(months, factories, rule=max_prod_rule)

    def demand_rule(mdl, mo):
        return sum(mdl.prod[mo, f] for f in factories) >= demand[mo]

    model.demand_con = pyo.Constraint(months, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}