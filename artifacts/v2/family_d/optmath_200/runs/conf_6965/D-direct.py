import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    select_limit = params["select_limit"]
    dispersion = params["dispersion"]
    model = pyo.ConcreteModel()
    locations = [0, 1, 2, 3, 4]
    model.x = pyo.Var(locations, domain=pyo.Binary)
    pair_indices = [(i, j) for i in locations for j in locations if i != j]
    model.y = pyo.Var(pair_indices, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(dispersion[i][j] * model.y[i, j] for i, j in pair_indices),
        sense=pyo.maximize,
    )
    model.facility_limit = pyo.Constraint(
        expr=sum(model.x[i] for i in locations) == select_limit
    )

    def activate_upper_i(mod, i, j):
        return mod.y[i, j] <= mod.x[i]

    model.activate_upper_i = pyo.Constraint(pair_indices, rule=activate_upper_i)

    def activate_upper_j(mod, i, j):
        return mod.y[i, j] <= mod.x[j]

    model.activate_upper_j = pyo.Constraint(pair_indices, rule=activate_upper_j)

    def activate_lower(mod, i, j):
        return mod.y[i, j] >= mod.x[i] + mod.x[j] - 1

    model.activate_lower = pyo.Constraint(pair_indices, rule=activate_lower)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}