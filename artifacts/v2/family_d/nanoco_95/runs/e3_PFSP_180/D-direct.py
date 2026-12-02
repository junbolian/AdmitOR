import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    p = params["p"]
    n_jobs = len(p)
    n_mach = len(p[0]) if n_jobs > 0 else 0

    model = pyo.ConcreteModel()
    model.J = pyo.RangeSet(0, n_jobs - 1)
    model.Mach = pyo.RangeSet(0, n_mach - 1)
    model.K = pyo.RangeSet(0, n_jobs - 1)

    model.x = pyo.Var(model.J, model.K, domain=pyo.Binary)
    model.C = pyo.Var(model.K, model.Mach, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return mod.C[n_jobs - 1, n_mach - 1]
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def one_pos_per_job(mod, j):
        return sum(mod.x[j, k] for k in mod.K) == 1
    model.one_pos = pyo.Constraint(model.J, rule=one_pos_per_job)

    def one_job_per_pos(mod, k):
        return sum(mod.x[j, k] for j in mod.J) == 1
    model.one_job = pyo.Constraint(model.K, rule=one_job_per_pos)

    model.timing = pyo.ConstraintList()
    for k in range(n_jobs):
        for mach in range(n_mach):
            if k == 0 and mach == 0:
                model.timing.add(
                    model.C[k, mach] >= sum(p[j][mach] * model.x[j, k] for j in range(n_jobs))
                )
            if mach >= 1:
                model.timing.add(
                    model.C[k, mach] >= model.C[k, mach - 1] + sum(p[j][mach] * model.x[j, k] for j in range(n_jobs))
                )
            if k >= 1:
                model.timing.add(
                    model.C[k, mach] >= model.C[k - 1, mach] + sum(p[j][mach] * model.x[j, k] for j in range(n_jobs))
                )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}