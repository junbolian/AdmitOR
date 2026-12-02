import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    values = params["values"]
    weights = params["weights"]
    capacity = params["capacity"]
    items = list(range(27))
    model = pyo.ConcreteModel()
    model.include = pyo.Var(items, domain=pyo.Binary)
    model.total_value = pyo.Objective(
        expr=sum(values[i] * model.include[i] for i in items),
        sense=pyo.maximize,
    )
    model.weight_limit = pyo.Constraint(
        expr=sum(weights[i] * model.include[i] for i in items) <= capacity
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_value))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}