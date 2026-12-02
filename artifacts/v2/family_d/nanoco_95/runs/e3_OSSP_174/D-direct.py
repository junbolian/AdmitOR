import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    jobs = [0, 1, 2]
    machines = [0, 1, 2]
    p = {
        (0, 0): params["duration_J0_M0"],
        (0, 1): params["duration_J0_M1"],
        (0, 2): params["duration_J0_M2"],
        (1, 0): params["duration_J1_M0"],
        (1, 1): params["duration_J1_M1"],
        (1, 2): params["duration_J1_M2"],
        (2, 0): params["duration_J2_M0"],
        (2, 1): params["duration_J2_M1"],
        (2, 2): params["duration_J2_M2"],
    }
    bigM = sum(p.values())

    model = pyo.ConcreteModel()
    model.S = pyo.Var(jobs, machines, domain=pyo.NonNegativeReals)
    model.Cmax = pyo.Var(domain=pyo.NonNegativeReals)
    model.Y = pyo.Var(jobs, jobs, machines, domain=pyo.Binary)
    model.Z = pyo.Var(jobs, machines, machines, domain=pyo.Binary)

    model.obj = pyo.Objective(expr=model.Cmax, sense=pyo.minimize)

    def cmax_rule(model, j, m):
        return model.Cmax >= model.S[j, m] + p[j, m]
    model.completion = pyo.Constraint(jobs, machines, rule=cmax_rule)

    def mach_disjunct1(model, j1, j2, m):
        if j1 >= j2:
            return pyo.Constraint.Skip
        return model.S[j1, m] + p[j1, m] <= model.S[j2, m] + bigM * (1 - model.Y[j1, j2, m])
    model.machine_order1 = pyo.Constraint(jobs, jobs, machines, rule=mach_disjunct1)

    def mach_disjunct2(model, j1, j2, m):
        if j1 >= j2:
            return pyo.Constraint.Skip
        return model.S[j2, m] + p[j2, m] <= model.S[j1, m] + bigM * model.Y[j1, j2, m]
    model.machine_order2 = pyo.Constraint(jobs, jobs, machines, rule=mach_disjunct2)

    def job_disjunct1(model, j, m1, m2):
        if m1 >= m2:
            return pyo.Constraint.Skip
        return model.S[j, m1] + p[j, m1] <= model.S[j, m2] + bigM * (1 - model.Z[j, m1, m2])
    model.job_order1 = pyo.Constraint(jobs, machines, machines, rule=job_disjunct1)

    def job_disjunct2(model, j, m1, m2):
        if m1 >= m2:
            return pyo.Constraint.Skip
        return model.S[j, m2] + p[j, m2] <= model.S[j, m1] + bigM * model.Z[j, m1, m2]
    model.job_order2 = pyo.Constraint(jobs, machines, machines, rule=job_disjunct2)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except (ValueError, TypeError):
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}