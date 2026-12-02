import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit_per_unit"]
    cons = params["resource_consumption_per_unit"]
    cap = params["resource_capacity"]
    ub = params["production_upper_bounds"]
    n = 25
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(n), domain=pyo.NonNegativeReals)
    for i in range(n):
        model.x[i].setub(ub[i])
    model.obj = pyo.Objective(
        expr=sum(profit[i] * model.x[i] for i in range(n)),
        sense=pyo.maximize,
    )
    model.resource_limit = pyo.Constraint(
        expr=sum(cons[i] * model.x[i] for i in range(n)) <= cap
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}