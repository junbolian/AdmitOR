import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    factories = range(6)
    months = range(6)
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]

    model.operate = pyo.Var(factories, months, domain=pyo.Binary)
    model.produce = pyo.Var(factories, months, domain=pyo.NonNegativeReals)

    def objective_rule(mod):
        return sum(
            fixed_cost[f] * mod.operate[f, t] + variable_cost[f] * mod.produce[f, t]
            for f in factories
            for t in months
        )

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def min_production_rule(mod, f, t):
        return mod.produce[f, t] >= min_production[f] * mod.operate[f, t]

    model.min_production_limit = pyo.Constraint(factories, months, rule=min_production_rule)

    def max_production_rule(mod, f, t):
        return mod.produce[f, t] <= max_production[f] * mod.operate[f, t]

    model.max_production_limit = pyo.Constraint(factories, months, rule=max_production_rule)

    def demand_rule(mod, t):
        return sum(mod.produce[f, t] for f in factories) >= demand[t]

    model.meet_demand = pyo.Constraint(months, rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}