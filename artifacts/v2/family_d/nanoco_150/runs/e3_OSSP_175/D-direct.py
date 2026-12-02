import pyomo.environ as pyo

def solve(params):
    processing_times = params["processing_times"]
    jobs = [0, 1, 2]
    machines = [0, 1, 2]
    p = {(j, m): processing_times[j][m] for j in jobs for m in machines}
    bigM = sum(p.values())
    job_pairs = [(j1, j2) for j1 in jobs for j2 in jobs if j1 < j2]
    mach_pairs = [(m1, m2) for m1 in machines for m2 in machines if m1 < m2]

    model = pyo.ConcreteModel()
    model.JP = pyo.Set(initialize=job_pairs, dimen=2)
    model.MP = pyo.Set(initialize=mach_pairs, dimen=2)
    model.S = pyo.Var(jobs, machines, domain=pyo.NonNegativeReals)
    model.Cmax = pyo.Var(domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.JP, machines, domain=pyo.Binary)
    model.z = pyo.Var(jobs, model.MP, domain=pyo.Binary)

    def mach_before(model, j1, j2, m):
        return model.S[j1, m] + p[j1, m] <= model.S[j2, m] + bigM * (1 - model.y[j1, j2, m])
    model.mach_before = pyo.Constraint(model.JP, machines, rule=mach_before)

    def mach_after(model, j1, j2, m):
        return model.S[j2, m] + p[j2, m] <= model.S[j1, m] + bigM * model.y[j1, j2, m]
    model.mach_after = pyo.Constraint(model.JP, machines, rule=mach_after)

    def job_before(model, j, m1, m2):
        return model.S[j, m1] + p[j, m1] <= model.S[j, m2] + bigM * (1 - model.z[j, m1, m2])
    model.job_before = pyo.Constraint(jobs, model.MP, rule=job_before)

    def job_after(model, j, m1, m2):
        return model.S[j, m2] + p[j, m2] <= model.S[j, m1] + bigM * model.z[j, m1, m2]
    model.job_after = pyo.Constraint(jobs, model.MP, rule=job_after)

    def cmax_constr(model, j, m):
        return model.Cmax >= model.S[j, m] + p[j, m]
    model.cmax_constr = pyo.Constraint(jobs, machines, rule=cmax_constr)

    model.obj = pyo.Objective(expr=model.Cmax, sense=pyo.minimize)

    from pyomo.contrib.appsi.solvers.highs import Highs
    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}