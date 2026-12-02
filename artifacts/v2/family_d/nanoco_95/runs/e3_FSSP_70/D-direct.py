import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    p = params["processing_times"]
    J = [0, 1, 2]
    stations = [0, 1, 2]
    pair_list = [(i, j) for i in J for j in J if i < j]

    model = pyo.ConcreteModel()
    model.C = pyo.Var(J, stations, domain=pyo.NonNegativeReals)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)
    model.pairs = pyo.Set(initialize=pair_list, dimen=2)
    model.y = pyo.Var(model.pairs, stations, domain=pyo.Binary)

    total_time = sum(p[j][s] for j in J for s in stations)
    big_m = 2 * total_time

    model.objective = pyo.Objective(expr=model.makespan, sense=pyo.minimize)
    model.cons = pyo.ConstraintList()

    for j in J:
        model.cons.add(model.C[j, 0] >= p[j][0])
        for s in (1, 2):
            model.cons.add(model.C[j, s] >= model.C[j, s - 1] + p[j][s])
        model.cons.add(model.makespan >= model.C[j, 2])

    for i, j in pair_list:
        for s in stations:
            model.cons.add(
                model.C[j, s] >= model.C[i, s] + p[j][s] - big_m * (1 - model.y[i, j, s])
            )
            model.cons.add(
                model.C[i, s] >= model.C[j, s] + p[i][s] - big_m * model.y[i, j, s]
            )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}