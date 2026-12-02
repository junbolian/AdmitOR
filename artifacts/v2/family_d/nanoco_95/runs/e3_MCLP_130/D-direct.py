import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    service_range_km = params["service_range_km"]
    demands = params["demands"]
    distances = params["distances"]

    n_i = len(demands)
    n_j = len(distances[0])

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_i - 1)
    model.J = pyo.RangeSet(0, n_j - 1)

    model.x = pyo.Var(model.I, domain=pyo.Binary)
    model.y = pyo.Var(model.J, domain=pyo.Binary)

    def cover_rule(mod, i):
        return mod.x[i] <= sum(
            mod.y[j] for j in mod.J if distances[i][j] <= service_range_km
        )

    model.cover = pyo.Constraint(model.I, rule=cover_rule)
    model.choose = pyo.Constraint(expr=sum(model.y[j] for j in model.J) == 2)
    model.obj = pyo.Objective(
        expr=sum(demands[i] * model.x[i] for i in model.I),
        sense=pyo.maximize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}