import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    activation_cost = params["activation_cost"]
    production_cost = params["production_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]
    num_factories = len(activation_cost)
    num_months = len(demand)
    model = pyo.ConcreteModel()
    model.F = pyo.RangeSet(0, num_factories - 1)
    model.T = pyo.RangeSet(0, num_months - 1)
    model.run = pyo.Var(model.F, model.T, domain=pyo.Binary)
    model.prod = pyo.Var(model.F, model.T, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            activation_cost[f] * mdl.run[f, t] + production_cost[f] * mdl.prod[f, t]
            for f in mdl.F for t in mdl.T
        )

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_prod_rule(mdl, f, t):
        return mdl.prod[f, t] >= min_production[f] * mdl.run[f, t]

    model.min_prod_con = pyo.Constraint(model.F, model.T, rule=min_prod_rule)

    def max_prod_rule(mdl, f, t):
        return mdl.prod[f, t] <= max_production[f] * mdl.run[f, t]

    model.max_prod_con = pyo.Constraint(model.F, model.T, rule=max_prod_rule)

    def demand_rule(mdl, t):
        return sum(mdl.prod[f, t] for f in mdl.F) >= demand[t]

    model.demand_con = pyo.Constraint(model.T, rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}