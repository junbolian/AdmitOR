import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    processing_times = params["processing_times"]
    n_jobs = 3
    n_ops = 3
    machine_sequence = [1, 0, 2]
    op_for_machine = [1, 0, 2]
    p = [[processing_times[j][machine_sequence[o]] for o in range(n_ops)] for j in range(n_jobs)]
    BIGM = sum(processing_times[j][k] for j in range(n_jobs) for k in range(3))

    model = pyo.ConcreteModel()
    model.S = pyo.Var(range(n_jobs), range(n_ops), domain=pyo.NonNegativeReals)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    for j in range(n_jobs):
        for o in range(n_ops - 1):
            model.add_component(
                f"prec_{j}_{o}",
                pyo.Constraint(expr=model.S[j, o + 1] >= model.S[j, o] + p[j][o])
            )
        model.add_component(
            f"ms_{j}",
            pyo.Constraint(expr=model.makespan >= model.S[j, n_ops - 1] + p[j][n_ops - 1])
        )

    model.Y = pyo.Var(range(n_jobs), range(n_jobs), range(3), domain=pyo.Binary)
    for j1 in range(n_jobs):
        for j2 in range(j1 + 1, n_jobs):
            for mach in range(3):
                o = op_for_machine[mach]
                model.add_component(
                    f"disj_a_{j1}_{j2}_{mach}",
                    pyo.Constraint(
                        expr=model.S[j2, o] >= model.S[j1, o] + p[j1][o] - BIGM * (1 - model.Y[j1, j2, mach])
                    )
                )
                model.add_component(
                    f"disj_b_{j1}_{j2}_{mach}",
                    pyo.Constraint(
                        expr=model.S[j1, o] >= model.S[j2, o] + p[j2][o] - BIGM * model.Y[j1, j2, mach]
                    )
                )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}