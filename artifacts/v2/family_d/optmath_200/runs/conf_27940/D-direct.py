import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    target = params["target_times"]
    earliest = params["earliest_times"]
    latest = params["latest_times"]
    early_pen = params["early_penalties"]
    late_pen = params["late_penalties"]
    sep = {
        (0, 1): params["separation_0_1"],
        (0, 2): params["separation_0_2"],
        (0, 3): params["separation_0_3"],
        (1, 2): params["separation_1_2"],
        (1, 3): params["separation_1_3"],
        (2, 3): params["separation_2_3"],
    }
    aircraft = [0, 1, 2, 3]
    pairs = [(i, j) for i in aircraft for j in aircraft if i < j]
    time_span = max(latest) - min(earliest)
    M = time_span + max(sep.values()) + 1

    model = pyo.ConcreteModel()
    model.t = pyo.Var(aircraft, bounds=lambda mdl, i: (earliest[i], latest[i]))
    model.early = pyo.Var(aircraft, within=pyo.NonNegativeReals)
    model.late = pyo.Var(aircraft, within=pyo.NonNegativeReals)
    model.y = pyo.Var(pairs, within=pyo.Binary)

    def dev_rule(mdl, i):
        return mdl.t[i] + mdl.early[i] - mdl.late[i] == target[i]
    model.dev = pyo.Constraint(aircraft, rule=dev_rule)

    for i, j in pairs:
        model.add_component(
            f"sep_before_{i}_{j}",
            pyo.Constraint(expr=model.t[j] >= model.t[i] + sep[(i, j)] - M * (1 - model.y[i, j]))
        )
        model.add_component(
            f"sep_after_{i}_{j}",
            pyo.Constraint(expr=model.t[i] >= model.t[j] + sep[(i, j)] - M * model.y[i, j])
        )

    model.obj = pyo.Objective(
        expr=sum(early_pen[i] * model.early[i] + late_pen[i] * model.late[i] for i in aircraft),
        sense=pyo.minimize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}