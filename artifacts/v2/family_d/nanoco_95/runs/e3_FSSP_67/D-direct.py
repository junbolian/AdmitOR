import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    processing_times = params["processing_times"]
    num_stations = int(params["num_stations"])
    num_batches = int(params["num_batches"])

    # Support both flat batch-major lists and nested [batch][station] lists
    if len(processing_times) > 0 and isinstance(processing_times[0], (list, tuple)):
        p_lookup = {
            (b, s): float(processing_times[b][s])
            for b in range(num_batches)
            for s in range(num_stations)
        }
        total_p = float(sum(processing_times[b][s] for b in range(num_batches) for s in range(num_stations)))
    else:
        p_lookup = {
            (b, s): float(processing_times[b * num_stations + s])
            for b in range(num_batches)
            for s in range(num_stations)
        }
        total_p = float(sum(processing_times))

    model = pyo.ConcreteModel()
    model.B = pyo.RangeSet(0, num_batches - 1)
    model.S = pyo.RangeSet(0, num_stations - 1)
    model.p = pyo.Param(model.B, model.S, initialize=lambda mod, b, s: p_lookup[b, s])

    model.start = pyo.Var(model.B, model.S, domain=pyo.NonNegativeReals)

    def comp_expr(mod, b, s):
        return mod.start[b, s] + mod.p[b, s]

    model.comp = pyo.Expression(model.B, model.S, rule=comp_expr)

    def stage_prec(mod, b, s):
        if s == 0:
            return pyo.Constraint.Skip
        return mod.start[b, s] >= mod.comp[b, s - 1]

    model.stage_prec = pyo.Constraint(model.B, model.S, rule=stage_prec)

    pair_list = [(i, j) for i in range(num_batches) for j in range(i + 1, num_batches)]
    model.pairs = pyo.Set(initialize=pair_list, dimen=2)
    model.before = pyo.Var(model.pairs, model.S, domain=pyo.Binary)

    big_m = total_p if total_p > 0 else 1.0

    def disj_before(mod, i, j, s):
        return mod.start[j, s] >= mod.comp[i, s] - big_m * (1 - mod.before[i, j, s])

    def disj_after(mod, i, j, s):
        return mod.start[i, s] >= mod.comp[j, s] - big_m * mod.before[i, j, s]

    model.disj_before = pyo.Constraint(model.pairs, model.S, rule=disj_before)
    model.disj_after = pyo.Constraint(model.pairs, model.S, rule=disj_after)

    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)

    def ms_def(mod, b):
        return model.makespan >= model.comp[b, num_stations - 1]

    model.ms_def = pyo.Constraint(model.B, rule=ms_def)
    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or solver failed"}