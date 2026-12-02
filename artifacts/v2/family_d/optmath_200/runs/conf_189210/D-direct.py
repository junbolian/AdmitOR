import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    factories = list(range(5))
    months = list(range(5))

    model = pyo.ConcreteModel()

    model.operate = pyo.Var(factories, months, domain=pyo.Binary)
    model.produce = pyo.Var(factories, months, domain=pyo.NonNegativeReals)

    model.total_cost = pyo.Objective(
        expr=sum(
            fixed_cost[f] * model.operate[f, t] + variable_cost[f] * model.produce[f, t]
            for f in factories for t in months
        ),
        sense=pyo.minimize,
    )

    def min_prod_rule(mdl, f, t):
        return mdl.produce[f, t] >= min_production[f] * mdl.operate[f, t]

    model.min_production_con = pyo.Constraint(factories, months, rule=min_prod_rule)

    def max_prod_rule(mdl, f, t):
        return mdl.produce[f, t] <= max_production[f] * mdl.operate[f, t]

    model.max_production_con = pyo.Constraint(factories, months, rule=max_prod_rule)

    def demand_rule(mdl, t):
        return sum(mdl.produce[f, t] for f in factories) >= demand[t]

    model.demand_con = pyo.Constraint(months, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}