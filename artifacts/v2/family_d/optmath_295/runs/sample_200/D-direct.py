import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    p = params["processing_time"]
    big_M = params["big_M"]
    model = pyo.ConcreteModel()

    jobs = [0, 1, 2]
    op_indices = [0, 1]

    # Operations sharing each machine (structural assignment)
    machine_groups = [
        [(0, 0), (1, 0), (2, 1)],
        [(0, 1), (1, 1), (2, 0)]
    ]

    model.start = pyo.Var(jobs, op_indices, within=pyo.NonNegativeReals)
    model.makespan = pyo.Var(within=pyo.NonNegativeReals)

    pairs = []
    for group in machine_groups:
        n = len(group)
        for ii in range(n):
            for jj in range(ii + 1, n):
                pairs.append((group[ii], group[jj]))

    model.before = pyo.Var(pairs, within=pyo.Binary)

    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    model.precedence = pyo.ConstraintList()
    for j in jobs:
        model.precedence.add(model.start[j, 1] >= model.start[j, 0] + p)

    model.ms_cons = pyo.ConstraintList()
    for j in jobs:
        for o in op_indices:
            model.ms_cons.add(model.makespan >= model.start[j, o] + p)

    model.disjunct = pyo.ConstraintList()
    for pr in pairs:
        op_a, op_b = pr
        model.disjunct.add(
            model.start[op_b] >= model.start[op_a] + p - big_M * (1 - model.before[pr])
        )
        model.disjunct.add(
            model.start[op_a] >= model.start[op_b] + p - big_M * model.before[pr]
        )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}