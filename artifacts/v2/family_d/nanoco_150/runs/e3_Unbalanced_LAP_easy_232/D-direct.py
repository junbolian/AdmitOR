import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    n = 6
    model = pyo.ConcreteModel()
    model.T = pyo.RangeSet(0, n - 1)
    model.J = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.T, model.J, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(cost_matrix[i][j] * model.x[i, j] for i in model.T for j in model.J),
        sense=pyo.minimize,
    )
    model.tech_con = pyo.Constraint(
        model.T, rule=lambda mod, i: sum(mod.x[i, j] for j in mod.J) == 1
    )
    model.job_con = pyo.Constraint(
        model.J, rule=lambda mod, j: sum(mod.x[i, j] for i in mod.T) == 1
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or solve failed"}
    return {"objective": obj_val, "status": "optimal"}