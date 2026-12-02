import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    weight = params["preference_edge_value"]
    model = pyo.ConcreteModel()
    allowed = [(1, 1), (2, 0), (2, 3), (2, 4), (3, 0), (4, 1), (4, 3)]
    model.x = pyo.Var(allowed, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=weight * sum(model.x[i, j] for (i, j) in allowed),
        sense=pyo.maximize,
    )
    model.participant_con = pyo.ConstraintList()
    for p in range(7):
        cars_p = [j for (i, j) in allowed if i == p]
        if cars_p:
            model.participant_con.add(sum(model.x[p, j] for j in cars_p) <= 1)
    model.car_con = pyo.ConstraintList()
    for c in range(5):
        parts_c = [i for (i, j) in allowed if j == c]
        if parts_c:
            model.car_con.add(sum(model.x[i, c] for i in parts_c) <= 1)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}