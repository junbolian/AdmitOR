import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    jobs = [0, 1, 2]
    stations = [0, 1, 2]
    p = {
        (0, 0): params["duration_P0_S0"],
        (0, 1): params["duration_P0_S1"],
        (0, 2): params["duration_P0_S2"],
        (1, 0): params["duration_P1_S0"],
        (1, 1): params["duration_P1_S1"],
        (1, 2): params["duration_P1_S2"],
        (2, 0): params["duration_P2_S0"],
        (2, 1): params["duration_P2_S1"],
        (2, 2): params["duration_P2_S2"],
    }
    big_m = sum(p.values())

    model.start = pyo.Var(jobs, stations, domain=pyo.NonNegativeReals)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)

    def makespan_rule(mod, j, s):
        return mod.makespan >= mod.start[j, s] + p[j, s]
    model.makespan_con = pyo.Constraint(jobs, stations, rule=makespan_rule)

    pair_list = [(0, 1), (0, 2), (1, 2)]
    model.pairs = pyo.Set(initialize=pair_list, dimen=1)

    model.job_prec = pyo.Var(jobs, model.pairs, domain=pyo.Binary)

    def job_seq_fwd(mod, j, pair):
        a, b = pair
        return mod.start[j, a] + p[j, a] <= mod.start[j, b] + big_m * (1 - mod.job_prec[j, pair])
    model.job_seq_fwd_con = pyo.Constraint(jobs, model.pairs, rule=job_seq_fwd)

    def job_seq_bwd(mod, j, pair):
        a, b = pair
        return mod.start[j, b] + p[j, b] <= mod.start[j, a] + big_m * mod.job_prec[j, pair]
    model.job_seq_bwd_con = pyo.Constraint(jobs, model.pairs, rule=job_seq_bwd)

    model.station_prec = pyo.Var(stations, model.pairs, domain=pyo.Binary)

    def station_seq_fwd(mod, s, pair):
        a, b = pair
        return mod.start[a, s] + p[a, s] <= mod.start[b, s] + big_m * (1 - mod.station_prec[s, pair])
    model.station_seq_fwd_con = pyo.Constraint(stations, model.pairs, rule=station_seq_fwd)

    def station_seq_bwd(mod, s, pair):
        a, b = pair
        return mod.start[b, s] + p[b, s] <= mod.start[a, s] + big_m * mod.station_prec[s, pair]
    model.station_seq_bwd_con = pyo.Constraint(stations, model.pairs, rule=station_seq_bwd)

    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}