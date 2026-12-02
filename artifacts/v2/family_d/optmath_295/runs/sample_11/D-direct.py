import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_margins = params["profit_margins"]
    resource_coefficients = params["resource_coefficients"]
    resource_capacity = params["resource_capacity"]
    production_capacities = params["production_capacities"]

    n_items = 45
    model = pyo.ConcreteModel()
    model.item_set = pyo.RangeSet(0, n_items - 1)

    def bounds_rule(mdl, i):
        return (0, production_capacities[i])
    model.x = pyo.Var(model.item_set, bounds=bounds_rule)

    def obj_rule(mdl):
        return sum(profit_margins[i] * mdl.x[i] for i in mdl.item_set)
    model.profit = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def resource_rule(mdl):
        return sum(resource_coefficients[i] * mdl.x[i] for i in mdl.item_set) <= resource_capacity
    model.resource_limit = pyo.Constraint(rule=resource_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.profit))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}