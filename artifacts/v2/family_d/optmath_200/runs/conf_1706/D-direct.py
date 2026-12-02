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
    model.F = pyo.RangeSet(0, n_factories - 1)
    model.T = pyo.RangeSet(0, n_months - 1)

    model.run = pyo.Var(model.F, model.T, domain=pyo.Binary)
    model.prod = pyo.Var(model.F, model.T, domain=pyo.NonNegativeReals)

    def min_prod_rule(mdl, f, t):
        return mdl.prod[f, t] >= min_production[f] * mdl.run[f, t]
    model.min_prod = pyo.Constraint(model.F, model.T, rule=min_prod_rule)

    def max_prod_rule(mdl, f, t):
        return mdl.prod[f, t] <= max_production[f] * mdl.run[f, t]
    model.max_prod = pyo.Constraint(model.F, model.T, rule=max_prod_rule)

    def demand_rule(mdl, t):
        return sum(mdl.prod[f, t] for f in mdl.F) >= demand[t]
    model.meet_demand = pyo.Constraint(model.T, rule=demand_rule)

    def total_cost_rule(mdl):
        return sum(
            fixed_cost[f] * mdl.run[f, t] + variable_cost[f] * mdl.prod[f, t]
            for f in mdl.F for t in mdl.T
        )
    model.obj = pyo.Objective(rule=total_cost_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}