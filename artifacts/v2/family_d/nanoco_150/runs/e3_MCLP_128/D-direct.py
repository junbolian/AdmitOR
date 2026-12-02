import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demands = params["demands"]
    coverage_radius = params["coverage_radius"]
    travel_times = params["travel_times"]
    n_comm = len(demands)
    n_dep = len(travel_times[0])
    model = pyo.ConcreteModel()
    model.comm = pyo.RangeSet(0, n_comm - 1)
    model.dep = pyo.RangeSet(0, n_dep - 1)
    model.y = pyo.Var(model.dep, domain=pyo.Binary)
    model.x = pyo.Var(model.comm, domain=pyo.Binary)

    def cover_rule(mdl, i):
        return mdl.x[i] <= sum(
            mdl.y[j] for j in mdl.dep if travel_times[i][j] <= coverage_radius
        )

    model.cover_con = pyo.Constraint(model.comm, rule=cover_rule)
    model.exact_depots = pyo.Constraint(
        expr=sum(model.y[j] for j in model.dep) == 4
    )
    model.obj = pyo.Objective(
        expr=sum(demands[i] * model.x[i] for i in model.comm),
        sense=pyo.maximize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}