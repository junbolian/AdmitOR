import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    J = [0, 1, 2]
    M = [0, 1, 2]
    p = {
        (0, 0): params["processing_time_J0_M0"],
        (0, 1): params["processing_time_J0_M1"],
        (0, 2): params["processing_time_J0_M2"],
        (1, 0): params["processing_time_J1_M0"],
        (1, 1): params["processing_time_J1_M1"],
        (1, 2): params["processing_time_J1_M2"],
        (2, 0): params["processing_time_J2_M0"],
        (2, 1): params["processing_time_J2_M1"],
        (2, 2): params["processing_time_J2_M2"],
    }
    BigM = sum(p.values())
    job_pairs = [(j, k) for j in J for k in J if j < k]
    mach_pairs = [(a, b) for a in M for b in M if a < b]

    model.start = pyo.Var(J, M, domain=pyo.NonNegativeReals)
    model.Cmax = pyo.Var(domain=pyo.NonNegativeReals)
    model.prec_m = pyo.Var(job_pairs, M, domain=pyo.Binary)
    model.prec_j = pyo.Var(J, mach_pairs, domain=pyo.Binary)

    def cmax_rule(model, j, mach):
        return model.Cmax >= model.start[j, mach] + p[j, mach]
    model.cmax_con = pyo.Constraint(J, M, rule=cmax_rule)

    def mach_prec1(model, j, k, mach):
        return model.start[j, mach] + p[j, mach] <= model.start[k, mach] + BigM * (1 - model.prec_m[j, k, mach])
    model.mach_con1 = pyo.Constraint(job_pairs, M, rule=mach_prec1)

    def mach_prec2(model, j, k, mach):
        return model.start[k, mach] + p[k, mach] <= model.start[j, mach] + BigM * model.prec_m[j, k, mach]
    model.mach_con2 = pyo.Constraint(job_pairs, M, rule=mach_prec2)

    def job_prec1(model, j, a, b):
        return model.start[j, a] + p[j, a] <= model.start[j, b] + BigM * (1 - model.prec_j[j, a, b])
    model.job_con1 = pyo.Constraint(J, mach_pairs, rule=job_prec1)

    def job_prec2(model, j, a, b):
        return model.start[j, b] + p[j, b] <= model.start[j, a] + BigM * model.prec_j[j, a, b]
    model.job_con2 = pyo.Constraint(J, mach_pairs, rule=job_prec2)

    model.obj = pyo.Objective(expr=model.Cmax, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'solve failed'}