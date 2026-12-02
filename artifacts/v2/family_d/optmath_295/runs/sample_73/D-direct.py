import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    values = params["values"]
    weights = params["weights"]
    if isinstance(values, dict):
        items = list(values.keys())
    else:
        items = list(range(len(values)))
    model = pyo.ConcreteModel()
    model.x = pyo.Var(items, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(values[i] * model.x[i] for i in items),
        sense=pyo.maximize,
    )
    model.capacity_con = pyo.Constraint(
        expr=sum(weights[i] * model.x[i] for i in items) <= capacity
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}