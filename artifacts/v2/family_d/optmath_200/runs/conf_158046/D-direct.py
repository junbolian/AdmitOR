import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    resource_coeff = params["resource_coeff"]
    resource_total = params["resource_total"]
    capacity = params["capacity"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 22)

    def bounds_rule(mdl, i):
        return (0, capacity[i])
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals, bounds=bounds_rule)

    def res_rule(mdl):
        return sum(resource_coeff[i] * mdl.x[i] for i in mdl.I) <= resource_total
    model.resource_limit = pyo.Constraint(rule=res_rule)

    def obj_rule(mdl):
        return sum(profit[i] * mdl.x[i] for i in mdl.I)
    model.profit_obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.profit_obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}