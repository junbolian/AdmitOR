import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    monthly_demand = params["monthly_demand"]

    factories = [0, 1, 2]
    months = [0, 1, 2, 3]

    model = pyo.ConcreteModel()

    model.y = pyo.Var(factories, months, domain=pyo.Binary)
    model.x = pyo.Var(factories, months, domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=sum(
            fixed_cost[f] * model.y[f, t] + variable_cost[f] * model.x[f, t]
            for f in factories
            for t in months
        ),
        sense=pyo.minimize,
    )

    def prod_min_rule(mdl, f, t):
        return mdl.x[f, t] >= min_production[f] * mdl.y[f, t]

    model.prod_min = pyo.Constraint(factories, months, rule=prod_min_rule)

    def prod_max_rule(mdl, f, t):
        return mdl.x[f, t] <= max_production[f] * mdl.y[f, t]

    model.prod_max = pyo.Constraint(factories, months, rule=prod_max_rule)

    def demand_rule(mdl, t):
        return sum(mdl.x[f, t] for f in factories) >= monthly_demand[t]

    model.demand = pyo.Constraint(months, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}