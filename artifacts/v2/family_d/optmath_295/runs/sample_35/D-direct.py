import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit_per_unit"]
    consumption = params["resource_consumption_per_unit"]
    capacity = params["resource_capacity"]
    upper = params["production_upper_limits"]
    n = len(profit)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(profit[i] * mdl.x[i] for i in mdl.I)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def resource_rule(mdl):
        return sum(consumption[i] * mdl.x[i] for i in mdl.I) <= capacity
    model.resource_con = pyo.Constraint(rule=resource_rule)

    def upper_rule(mdl, i):
        return mdl.x[i] <= upper[i]
    model.upper_con = pyo.Constraint(model.I, rule=upper_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}