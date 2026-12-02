import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.x0 = pyo.Var(domain=pyo.Binary)
    model.x1 = pyo.Var(domain=pyo.Binary)
    model.x2 = pyo.Var(domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=(
            params["value_item0"] * model.x0
            + params["value_item1"] * model.x1
            + params["value_item2"] * model.x2
        ),
        sense=pyo.maximize,
    )
    model.weight_con = pyo.Constraint(
        expr=(
            params["weight_item0"] * model.x0
            + params["weight_item1"] * model.x1
            + params["weight_item2"] * model.x2
            <= params["capacity"]
        )
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}