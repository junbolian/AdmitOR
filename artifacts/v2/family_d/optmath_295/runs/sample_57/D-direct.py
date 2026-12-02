import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    resource_rate = params["resource_rate"]
    resource_capacity = params["resource_capacity"]
    production_limit = params["production_limit"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 43)

    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(profit[i] * mdl.x[i] for i in mdl.I)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def resource_rule(mdl):
        return sum(resource_rate[i] * mdl.x[i] for i in mdl.I) <= resource_capacity
    model.resource_con = pyo.Constraint(rule=resource_rule)

    def limit_rule(mdl, i):
        return mdl.x[i] <= production_limit[i]
    model.limit_con = pyo.Constraint(model.I, rule=limit_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}