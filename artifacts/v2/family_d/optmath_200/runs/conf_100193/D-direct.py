import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.x_A = pyo.Var(domain=pyo.Binary)
    model.x_B = pyo.Var(domain=pyo.Binary)
    model.x_C = pyo.Var(domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=(
            params["value_A"] * model.x_A
            + params["value_B"] * model.x_B
            + params["value_C"] * model.x_C
        ),
        sense=pyo.maximize,
    )
    model.capacity_con = pyo.Constraint(
        expr=(
            params["weight_A"] * model.x_A
            + params["weight_B"] * model.x_B
            + params["weight_C"] * model.x_C
            <= params["capacity"]
        )
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}