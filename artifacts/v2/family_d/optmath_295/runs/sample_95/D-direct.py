import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    shipments = range(9)
    values = [params[f"value_{i}"] for i in shipments]
    weights = [params[f"weight_{i}"] for i in shipments]
    capacity = params["capacity"]
    model.x = pyo.Var(shipments, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(values[i] * model.x[i] for i in shipments),
        sense=pyo.maximize,
    )
    model.weight_con = pyo.Constraint(
        expr=sum(weights[i] * model.x[i] for i in shipments) <= capacity
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}