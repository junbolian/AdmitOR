import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    num_factories = len(fixed_cost)
    num_months = len(demand)

    model = pyo.ConcreteModel()
    model.F = pyo.RangeSet(0, num_factories - 1)
    model.T = pyo.RangeSet(0, num_months - 1)

    model.run = pyo.Var(model.F, model.T, domain=pyo.Binary)
    model.prod = pyo.Var(model.F, model.T, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(
            fixed_cost[f] * m.run[f, t] + variable_cost[f] * m.prod[f, t]
            for f in m.F for t in m.T
        )

    model.total_cost = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_prod_rule(m, f, t):
        return m.prod[f, t] >= min_production[f] * m.run[f, t]

    model.min_prod_con = pyo.Constraint(model.F, model.T, rule=min_prod_rule)

    def max_prod_rule(m, f, t):
        return m.prod[f, t] <= max_production[f] * m.run[f, t]

    model.max_prod_con = pyo.Constraint(model.F, model.T, rule=max_prod_rule)

    def demand_rule(m, t):
        return sum(m.prod[f, t] for f in m.F) >= demand[t]

    model.demand_con = pyo.Constraint(model.T, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}