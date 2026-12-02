import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    consumption = params["consumption"]
    capacity = params["capacity"]
    upper_limit = params["upper_limit"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 19)

    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    for idx in model.I:
        model.x[idx].setub(upper_limit[idx])

    model.obj = pyo.Objective(
        expr=sum(profit[i] * model.x[i] for i in model.I),
        sense=pyo.maximize,
    )

    model.resource_con = pyo.Constraint(
        expr=sum(consumption[i] * model.x[i] for i in model.I) <= capacity
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "failed"}