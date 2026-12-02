import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit_per_unit"]
    consumption = params["resource_consumption"]
    capacity = params["resource_capacity"]
    limits = params["production_limit"]
    n = 42
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(profit[i] * model.x[i] for i in model.I),
        sense=pyo.maximize,
    )
    model.resource = pyo.Constraint(
        expr=sum(consumption[i] * model.x[i] for i in model.I) <= capacity
    )
    def limit_rule(mdl, i):
        return mdl.x[i] <= limits[i]
    model.prod_limits = pyo.Constraint(model.I, rule=limit_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}