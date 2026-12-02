import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    proc_times = [
        params["processing_time_W0"],
        params["processing_time_W1"],
        params["processing_time_W2"],
        params["processing_time_W3"],
    ]
    model = pyo.ConcreteModel()
    jobs = [0, 1, 2, 3]
    positions = [0, 1, 2, 3]
    machines = [0, 1, 2]
    model.x = pyo.Var(jobs, positions, domain=pyo.Binary)
    model.C = pyo.Var(positions, machines, domain=pyo.NonNegativeReals)

    def one_job_per_pos(mdl, pos):
        return sum(mdl.x[j, pos] for j in jobs) == 1
    model.one_per_pos = pyo.Constraint(positions, rule=one_job_per_pos)

    def one_pos_per_job(mdl, j):
        return sum(mdl.x[j, pos] for pos in positions) == 1
    model.one_per_job = pyo.Constraint(jobs, rule=one_pos_per_job)

    def start_first(mdl):
        return mdl.C[0, 0] >= sum(proc_times[j][0] * mdl.x[j, 0] for j in jobs)
    model.start_first = pyo.Constraint(rule=start_first)

    def seq_first_machine(mdl, pos):
        if pos == 0:
            return pyo.Constraint.Skip
        return mdl.C[pos, 0] >= mdl.C[pos - 1, 0] + sum(proc_times[j][0] * mdl.x[j, pos] for j in jobs)
    model.seq_first = pyo.Constraint(positions, rule=seq_first_machine)

    def seq_within(mdl, pos, mach):
        if mach == 0:
            return pyo.Constraint.Skip
        return mdl.C[pos, mach] >= mdl.C[pos, mach - 1] + sum(proc_times[j][mach] * mdl.x[j, pos] for j in jobs)
    model.seq_within = pyo.Constraint(positions, machines, rule=seq_within)

    def seq_between(mdl, pos, mach):
        if pos == 0 or mach == 0:
            return pyo.Constraint.Skip
        return mdl.C[pos, mach] >= mdl.C[pos - 1, mach] + sum(proc_times[j][mach] * mdl.x[j, pos] for j in jobs)
    model.seq_between = pyo.Constraint(positions, machines, rule=seq_between)

    model.makespan = pyo.Objective(expr=model.C[3, 2], sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.makespan))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}