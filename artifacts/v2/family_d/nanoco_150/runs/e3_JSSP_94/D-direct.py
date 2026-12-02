import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    jobs = [0, 1, 2]
    steps = [0, 1, 2]

    p = {
        (0, 0): params["cycle_time_J0_M1"],
        (0, 1): params["cycle_time_J0_M0"],
        (0, 2): params["cycle_time_J0_M2"],
        (1, 0): params["cycle_time_J1_M1"],
        (1, 1): params["cycle_time_J1_M2"],
        (1, 2): params["cycle_time_J1_M0"],
        (2, 0): params["cycle_time_J2_M1"],
        (2, 1): params["cycle_time_J2_M0"],
        (2, 2): params["cycle_time_J2_M2"],
    }

    bigM = sum(p.values())

    model.S = pyo.Var(jobs, steps, domain=pyo.NonNegativeReals)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    model.prec = pyo.Constraint(
        jobs, [0, 1],
        rule=lambda m, j, k: m.S[j, k + 1] >= m.S[j, k] + p[j, k]
    )

    model.ms_con = pyo.Constraint(
        jobs,
        rule=lambda m, j: m.makespan >= m.S[j, 2] + p[j, 2]
    )

    ops_by_machine = {
        0: [(0, 1), (1, 2), (2, 1)],
        1: [(0, 0), (1, 0), (2, 0)],
        2: [(0, 2), (1, 1), (2, 2)],
    }

    pairs = []
    for ops in ops_by_machine.values():
        for i in range(len(ops)):
            for j in range(i + 1, len(ops)):
                pairs.append((ops[i], ops[j]))

    model.y = pyo.Var(range(len(pairs)), domain=pyo.Binary)
    model.disj = pyo.ConstraintList()
    for idx, (op1, op2) in enumerate(pairs):
        j1, k1 = op1
        j2, k2 = op2
        model.disj.add(
            model.S[j2, k2] >= model.S[j1, k1] + p[j1, k1] - bigM * (1 - model.y[idx])
        )
        model.disj.add(
            model.S[j1, k1] >= model.S[j2, k2] + p[j2, k2] - bigM * model.y[idx]
        )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}