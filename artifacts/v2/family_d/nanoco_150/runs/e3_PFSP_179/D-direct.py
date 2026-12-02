import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    pt = params["processing_times"]
    n_jobs = len(pt)
    n_stages = len(pt[0])
    jobs = range(n_jobs)
    stages = range(n_stages)
    positions = range(n_jobs)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(jobs, positions, domain=pyo.Binary)
    model.C = pyo.Var(positions, stages, domain=pyo.NonNegativeReals)

    def one_job_per_pos_rule(mdl, k):
        return sum(mdl.x[j, k] for j in jobs) == 1
    model.one_job_per_pos = pyo.Constraint(positions, rule=one_job_per_pos_rule)

    def one_pos_per_job_rule(mdl, j):
        return sum(mdl.x[j, k] for k in positions) == 1
    model.one_pos_per_job = pyo.Constraint(jobs, rule=one_pos_per_job_rule)

    def machine_precedence_rule(mdl, k, s):
        ptime = sum(pt[j][s] * mdl.x[j, k] for j in jobs)
        if k == 0:
            return mdl.C[k, s] >= ptime
        else:
            return mdl.C[k, s] >= mdl.C[k - 1, s] + ptime
    model.machine_precedence = pyo.Constraint(positions, stages, rule=machine_precedence_rule)

    def job_precedence_rule(mdl, k, s):
        ptime = sum(pt[j][s] * mdl.x[j, k] for j in jobs)
        return mdl.C[k, s] >= mdl.C[k, s - 1] + ptime
    model.job_precedence = pyo.Constraint(positions, range(1, n_stages), rule=job_precedence_rule)

    model.makespan = pyo.Objective(expr=model.C[n_jobs - 1, n_stages - 1], sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.makespan))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}