import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    resource_coefficient = params["resource_coefficient"]
    resource_capacity = params["resource_capacity"]
    production_limit = params["production_limit"]

    model = pyo.ConcreteModel()
    items = range(45)

    model.x = pyo.Var(items, bounds=lambda mdl, i: (0, production_limit[i]))

    model.objective = pyo.Objective(
        expr=sum(profit[i] * model.x[i] for i in items),
        sense=pyo.maximize,
    )

    model.resource_con = pyo.Constraint(
        expr=sum(resource_coefficient[i] * model.x[i] for i in items) <= resource_capacity
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}