import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
from collections import defaultdict

def solve(params):
    processing_times = params["processing_times"]
    machines = [
        [1, 0, 2],
        [2, 1, 0],
        [2, 1, 0],
    ]
    n_jobs = 3
    n_ops = 3
    J = range(n_jobs)
    K = range(n_ops)

    model = pyo.ConcreteModel()
    model.s = pyo.Var(J, K, domain=pyo.NonNegativeReals)
    model.Cmax = pyo.Var(domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.Cmax, sense=pyo.minimize)

    def prec_rule(mod, j, k):
        return mod.s[j, k] + processing_times[j][k] <= mod.s[j, k + 1]
    model.prec = pyo.Constraint(J, range(n_ops - 1), rule=prec_rule)

    def ms_rule(mod, j):
        return mod.Cmax >= mod.s[j, n_ops - 1] + processing_times[j][n_ops - 1]
    model.ms = pyo.Constraint(J, rule=ms_rule)

    ops_on_machine = defaultdict(list)
    for j in J:
        for k in K:
            ops_on_machine[machines[j][k]].append((j, k))

    pairs = []
    for opl in ops_on_machine.values():
        for i in range(len(opl)):
            for ii in range(i + 1, len(opl)):
                pairs.append((opl[i], opl[ii]))

    big_m = sum(sum(row) for row in processing_times)
    model.y = pyo.Var(range(len(pairs)), domain=pyo.Binary)

    def disj1_rule(mod, idx):
        (j1, k1), (j2, k2) = pairs[idx]
        return (mod.s[j1, k1] + processing_times[j1][k1]
                <= mod.s[j2, k2] + big_m * (1 - mod.y[idx]))

    def disj2_rule(mod, idx):
        (j1, k1), (j2, k2) = pairs[idx]
        return (mod.s[j2, k2] + processing_times[j2][k2]
                <= mod.s[j1, k1] + big_m * mod.y[idx])

    model.disj1 = pyo.Constraint(range(len(pairs)), rule=disj1_rule)
    model.disj2 = pyo.Constraint(range(len(pairs)), rule=disj2_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}