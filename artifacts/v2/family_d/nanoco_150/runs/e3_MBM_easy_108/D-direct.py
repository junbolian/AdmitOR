import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    patients = range(5)
    rooms = range(7)
    compat = [
        [0, 2, 4, 5],
        [2, 6],
        [0, 2, 3],
        [0, 4],
        [1, 2, 3, 4]
    ]
    edges = [(p, r) for p in patients for r in compat[p]]
    model.assign_edges = pyo.Set(initialize=edges, dimen=2)
    model.assign = pyo.Var(model.assign_edges, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(model.assign[e] for e in model.assign_edges),
        sense=pyo.maximize
    )

    def patient_limit(mdl, p):
        return sum(mdl.assign[p, r] for r in compat[p]) <= 1

    model.patient_limit = pyo.Constraint(patients, rule=patient_limit)
    room_to_pats = [[] for _ in rooms]
    for p in patients:
        for r in compat[p]:
            room_to_pats[r].append(p)

    def room_limit(mdl, r):
        return sum(mdl.assign[p, r] for p in room_to_pats[r]) <= 1

    model.room_limit = pyo.Constraint(rooms, rule=room_limit)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}