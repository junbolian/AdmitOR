import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit_per_unit"]
    hours = params["stage_hours_available"]
    times = params["stage_time_per_unit"]
    min_prod = params["min_production"]
    max_dem = params["max_demand"]

    n_prod = len(profit)
    n_stage = len(hours)

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, n_prod - 1)
    model.S = pyo.RangeSet(0, n_stage - 1)

    model.x = pyo.Var(model.P, domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=sum(profit[p] * model.x[p] for p in model.P),
        sense=pyo.maximize,
    )

    model.stage_limit = pyo.Constraint(
        model.S,
        rule=lambda mdl, s: sum(times[s][p] * mdl.x[p] for p in mdl.P) <= hours[s],
    )
    model.min_commit = pyo.Constraint(
        model.P,
        rule=lambda mdl, p: mdl.x[p] >= min_prod[p],
    )
    model.demand_cap = pyo.Constraint(
        model.P,
        rule=lambda mdl, p: mdl.x[p] <= max_dem[p],
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}