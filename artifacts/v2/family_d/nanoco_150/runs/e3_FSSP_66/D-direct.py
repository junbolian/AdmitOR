import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    processing_times = params["processing_times"]
    J = [0, 1, 2]
    machines = [0, 1, 2]
    bigM = sum(processing_times[j][mach] for j in J for mach in machines)
    pairs = [(j, k) for j in J for k in J if j < k]

    model = pyo.ConcreteModel()
    model.start_time = pyo.Var(J, machines, domain=pyo.NonNegativeReals)
    model.before = pyo.Var(pairs, machines, domain=pyo.Binary)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)

    model.prec = pyo.ConstraintList()
    for j in J:
        for mach_idx in [1, 2]:
            model.prec.add(
                model.start_time[j, mach_idx]
                >= model.start_time[j, mach_idx - 1] + processing_times[j][mach_idx - 1]
            )

    model.seq = pyo.ConstraintList()
    for mach in machines:
        for j, k in pairs:
            model.seq.add(
                model.start_time[k, mach]
                >= model.start_time[j, mach] + processing_times[j][mach]
                - bigM * (1 - model.before[j, k, mach])
            )
            model.seq.add(
                model.start_time[j, mach]
                >= model.start_time[k, mach] + processing_times[k][mach]
                - bigM * model.before[j, k, mach]
            )

    model.mk_con = pyo.ConstraintList()
    for j in J:
        model.mk_con.add(
            model.makespan >= model.start_time[j, 2] + processing_times[j][2]
        )

    model.objective = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "solve failed"}