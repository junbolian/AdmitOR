import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    values = params["values"]
    weights = params["weights"]
    n_items = len(values)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(n_items), domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(values[i] * model.x[i] for i in range(n_items)),
        sense=pyo.maximize,
    )
    model.capacity_con = pyo.Constraint(
        expr=sum(weights[i] * model.x[i] for i in range(n_items)) <= capacity
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}