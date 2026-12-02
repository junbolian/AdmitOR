import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    jobs = [0, 1, 2]
    stations = [0, 1, 2]
    p = {
        (0, 0): params["pt_0_0"],
        (0, 1): params["pt_0_1"],
        (0, 2): params["pt_0_2"],
        (1, 0): params["pt_1_0"],
        (1, 1): params["pt_1_1"],
        (1, 2): params["pt_1_2"],
        (2, 0): params["pt_2_0"],
        (2, 1): params["pt_2_1"],
        (2, 2): params["pt_2_2"],
    }
    model.C = pyo.Var(jobs, stations, domain=pyo.NonNegativeReals)
    model.MS = pyo.Var(domain=pyo.NonNegativeReals)
    pairs = [(0, 1), (0, 2), (1, 2)]
    model.seq = pyo.Var(pairs, stations, domain=pyo.Binary)
    BIGM = 1000

    def job_precedence(mdl, j, st):
        if st == 0:
            return mdl.C[j, st] >= p[j, st]
        return mdl.C[j, st] >= mdl.C[j, st - 1] + p[j, st]

    model.job_prec = pyo.Constraint(jobs, stations, rule=job_precedence)

    def order_jk(mdl, j, k, st):
        return mdl.C[k, st] >= mdl.C[j, st] + p[k, st] - BIGM * (1 - mdl.seq[j, k, st])

    model.order_before = pyo.Constraint(pairs, stations, rule=order_jk)

    def order_kj(mdl, j, k, st):
        return mdl.C[j, st] >= mdl.C[k, st] + p[j, st] - BIGM * mdl.seq[j, k, st]

    model.order_after = pyo.Constraint(pairs, stations, rule=order_kj)

    def makespan_def(mdl, j):
        return mdl.MS >= mdl.C[j, 2]

    model.ms_def = pyo.Constraint(jobs, rule=makespan_def)
    model.obj = pyo.Objective(expr=model.MS, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}