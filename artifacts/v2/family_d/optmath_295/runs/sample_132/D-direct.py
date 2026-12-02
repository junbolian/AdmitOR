import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.Selected = pyo.Var([1, 2, 3], domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=(
            params["cost_team1"] * model.Selected[1]
            + params["cost_team2"] * model.Selected[2]
            + params["cost_team3"] * model.Selected[3]
        ),
        sense=pyo.minimize,
    )
    model.c_1_3 = pyo.Constraint(
        expr=model.Selected[1] + model.Selected[3] >= params["rhs_1_3"]
    )
    model.c_1_2 = pyo.Constraint(
        expr=model.Selected[1] + model.Selected[2] >= params["rhs_1_2"]
    )
    model.c_2_only = pyo.Constraint(
        expr=model.Selected[2] >= params["rhs_2_only"]
    )
    model.c_1_2_3 = pyo.Constraint(
        expr=(
            model.Selected[1] + model.Selected[2] + model.Selected[3]
            >= params["rhs_1_2_3"]
        )
    )
    model.c_3_only = pyo.Constraint(
        expr=model.Selected[3] >= params["rhs_3_only"]
    )
    model.c_2_3 = pyo.Constraint(
        expr=model.Selected[2] + model.Selected[3] >= params["rhs_2_3"]
    )
    model.c_1_only = pyo.Constraint(
        expr=model.Selected[1] >= params["rhs_1_only"]
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}