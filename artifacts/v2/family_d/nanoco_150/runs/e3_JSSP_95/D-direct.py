import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    ptimes = params["processing_times"]
    n_jobs = 3
    n_ops = 3
    mach = [[2, 0, 1], [0, 2, 1], [0, 2, 1]]
    model = pyo.ConcreteModel()
    model.start = pyo.Var(range(n_jobs), range(n_ops), domain=pyo.NonNegativeReals)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    def precedence(mod, j, k):
        return mod.start[j, k + 1] >= mod.start[j, k] + ptimes[j][k]

    model.precedence = pyo.Constraint(range(n_jobs), range(n_ops - 1), rule=precedence)

    def ms_constr(mod, j):
        return mod.makespan >= mod.start[j, n_ops - 1] + ptimes[j][n_ops - 1]

    model.ms_constr = pyo.Constraint(range(n_jobs), rule=ms_constr)

    ops_per_machine = [[] for _ in range(3)]
    for j in range(n_jobs):
        for k in range(n_ops):
            ops_per_machine[mach[j][k]].append((j, k))

    pair_list = []
    for machine_ops in ops_per_machine:
        for a in range(len(machine_ops)):
            for b in range(a + 1, len(machine_ops)):
                pair_list.append((machine_ops[a], machine_ops[b]))

    n_pairs = len(pair_list)
    model.seq = pyo.Var(range(n_pairs), domain=pyo.Binary)
    bigM = sum(ptimes[j][k] for j in range(n_jobs) for k in range(n_ops))

    def order1(mod, idx):
        (j1, k1), (j2, k2) = pair_list[idx]
        return mod.start[j2, k2] >= mod.start[j1, k1] + ptimes[j1][k1] - bigM * (1 - mod.seq[idx])

    def order2(mod, idx):
        (j1, k1), (j2, k2) = pair_list[idx]
        return mod.start[j1, k1] >= mod.start[j2, k2] + ptimes[j2][k2] - bigM * mod.seq[idx]

    model.order1 = pyo.Constraint(range(n_pairs), rule=order1)
    model.order2 = pyo.Constraint(range(n_pairs), rule=order2)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}