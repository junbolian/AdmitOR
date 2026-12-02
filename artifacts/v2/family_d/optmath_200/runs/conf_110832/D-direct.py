import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_margins = params["profit_margins"]
    resource_consumption = params["resource_consumption"]
    resource_capacity = params["resource_capacity"]
    production_limits = params["production_limits"]
    n_items = len(profit_margins)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_items - 1)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    for i in model.I:
        model.x[i].setub(production_limits[i])
    model.obj = pyo.Objective(
        expr=sum(profit_margins[i] * model.x[i] for i in model.I),
        sense=pyo.maximize,
    )
    model.resource = pyo.Constraint(
        expr=sum(resource_consumption[i] * model.x[i] for i in model.I) <= resource_capacity
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}