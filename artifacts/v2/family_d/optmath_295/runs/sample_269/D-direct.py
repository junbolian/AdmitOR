import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    resource_consumption = params["resource_consumption"]
    resource_capacity = params["resource_capacity"]
    production_upper_limits = params["production_upper_limits"]

    model = pyo.ConcreteModel()
    items = range(15)

    model.x = pyo.Var(items, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(profit[i] * mod.x[i] for i in items)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def resource_rule(mod):
        return sum(resource_consumption[i] * mod.x[i] for i in items) <= resource_capacity
    model.resource_con = pyo.Constraint(rule=resource_rule)

    def upper_rule(mod, i):
        return mod.x[i] <= production_upper_limits[i]
    model.upper_con = pyo.Constraint(items, rule=upper_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}