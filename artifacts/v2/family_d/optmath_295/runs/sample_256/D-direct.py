import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    activation_cost = params["activation_cost"]
    production_cost = params["production_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    n_f = len(activation_cost)
    n_m = len(demand)

    model = pyo.ConcreteModel()

    model.run = pyo.Var(range(n_f), range(n_m), domain=pyo.Binary)
    model.prod = pyo.Var(range(n_f), range(n_m), domain=pyo.NonNegativeReals)

    def total_cost_rule(mdl):
        return sum(
            activation_cost[f] * mdl.run[f, t] + production_cost[f] * mdl.prod[f, t]
            for f in range(n_f) for t in range(n_m)
        )

    model.total_cost = pyo.Objective(rule=total_cost_rule, sense=pyo.minimize)

    def min_rule(mdl, f, t):
        return mdl.prod[f, t] >= min_production[f] * mdl.run[f, t]

    model.min_con = pyo.Constraint(range(n_f), range(n_m), rule=min_rule)

    def max_rule(mdl, f, t):
        return mdl.prod[f, t] <= max_production[f] * mdl.run[f, t]

    model.max_con = pyo.Constraint(range(n_f), range(n_m), rule=max_rule)

    def dem_rule(mdl, t):
        return sum(mdl.prod[f, t] for f in range(n_f)) >= demand[t]

    model.dem_con = pyo.Constraint(range(n_m), rule=dem_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}