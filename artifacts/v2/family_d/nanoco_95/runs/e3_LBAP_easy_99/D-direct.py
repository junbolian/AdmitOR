import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    duration_matrix = params["duration_matrix"]
    n_analysts = len(duration_matrix)
    n_incidents = len(duration_matrix[0]) if n_analysts > 0 else 0

    model = pyo.ConcreteModel()
    model.analysts = pyo.RangeSet(0, n_analysts - 1)
    model.incidents = pyo.RangeSet(0, n_incidents - 1)
    model.assign = pyo.Var(model.analysts, model.incidents, domain=pyo.Binary)
    model.max_duration = pyo.Var(domain=pyo.NonNegativeReals)

    def one_per_analyst(mod, i):
        return sum(mod.assign[i, j] for j in mod.incidents) == 1
    model.analyst_cover = pyo.Constraint(model.analysts, rule=one_per_analyst)

    def one_per_incident(mod, j):
        return sum(mod.assign[i, j] for i in mod.analysts) == 1
    model.incident_cover = pyo.Constraint(model.incidents, rule=one_per_incident)

    def bound_max(mod, i, j):
        return mod.max_duration >= duration_matrix[i][j] * mod.assign[i, j]
    model.max_bounds = pyo.Constraint(model.analysts, model.incidents, rule=bound_max)

    model.obj = pyo.Objective(expr=model.max_duration, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}