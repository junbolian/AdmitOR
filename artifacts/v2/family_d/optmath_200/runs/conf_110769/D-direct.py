import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    var_cost = params["var_cost"]
    min_prod = params["min_prod"]
    max_capacity = params["max_capacity"]
    demand = params["demand"]

    months = range(4)
    factories = range(4)

    model = pyo.ConcreteModel()
    model.run = pyo.Var(months, factories, domain=pyo.Binary)
    model.prod = pyo.Var(months, factories, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            fixed_cost[f] * mdl.run[t, f] + var_cost[f] * mdl.prod[t, f]
            for t in months
            for f in factories
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_rule(mdl, t, f):
        return mdl.prod[t, f] >= min_prod[f] * mdl.run[t, f]

    model.min_con = pyo.Constraint(months, factories, rule=min_rule)

    def max_rule(mdl, t, f):
        return mdl.prod[t, f] <= max_capacity[f] * mdl.run[t, f]

    model.max_con = pyo.Constraint(months, factories, rule=max_rule)

    def demand_rule(mdl, t):
        return sum(mdl.prod[t, f] for f in factories) >= demand[t]

    model.demand_con = pyo.Constraint(months, rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}