import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    values = params["values"]
    weights = params["weights"]
    model = pyo.ConcreteModel()
    model.crops = pyo.RangeSet(0, 24)
    model.x = pyo.Var(model.crops, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(values[i] * model.x[i] for i in model.crops),
        sense=pyo.maximize,
    )
    model.weight_con = pyo.Constraint(
        expr=sum(weights[i] * model.x[i] for i in model.crops) <= capacity
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}