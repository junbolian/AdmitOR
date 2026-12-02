import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_margin = params["profit_margin"]
    resource_usage = params["resource_usage"]
    capacity = params["capacity"]
    resource_limit = params["resource_limit"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 46)

    def bounds_rule(mod, i):
        return (0.0, capacity[i])

    model.x = pyo.Var(model.I, bounds=bounds_rule)

    def resource_rule(mod):
        return sum(resource_usage[i] * mod.x[i] for i in mod.I) <= resource_limit

    model.resource_con = pyo.Constraint(rule=resource_rule)

    def objective_rule(mod):
        return sum(profit_margin[i] * mod.x[i] for i in mod.I)

    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}

    return {"objective": obj_val, "status": "optimal"}