import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    values = params["values"]
    weights = params["weights"]
    n = len(values)
    model = pyo.ConcreteModel()
    model.I = pyo.Set(initialize=range(n))
    model.x = pyo.Var(model.I, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(values[i] * model.x[i] for i in model.I),
        sense=pyo.maximize,
    )
    model.weight_limit = pyo.Constraint(
        expr=sum(weights[i] * model.x[i] for i in model.I) <= capacity
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}