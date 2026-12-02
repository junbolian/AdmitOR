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
    model.F = pyo.Set(initialize=list(factories))
    model.T = pyo.Set(initialize=list(months))

    model.run = pyo.Var(model.F, model.T, domain=pyo.Binary)
    model.prod = pyo.Var(model.F, model.T, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(
            fixed_cost[f] * mod.run[f, t] + variable_cost[f] * mod.prod[f, t]
            for f in mod.F for t in mod.T
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_prod_rule(mod, f, t):
        return mod.prod[f, t] >= min_production[f] * mod.run[f, t]
    model.min_prod_con = pyo.Constraint(model.F, model.T, rule=min_prod_rule)

    def max_prod_rule(mod, f, t):
        return mod.prod[f, t] <= max_production[f] * mod.run[f, t]
    model.max_prod_con = pyo.Constraint(model.F, model.T, rule=max_prod_rule)

    def demand_rule(mod, t):
        return sum(mod.prod[f, t] for f in mod.F) >= demand[t]
    model.demand_con = pyo.Constraint(model.T, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}