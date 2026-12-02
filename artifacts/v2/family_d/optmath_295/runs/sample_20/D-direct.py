import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    P = range(7)
    C = range(7)
    pref = [
        params["preference_P0"],
        params["preference_P1"],
        params["preference_P2"],
        params["preference_P3"],
        params["preference_P4"],
        params["preference_P5"],
        params["preference_P6"],
    ]
    model.x = pyo.Var(P, C, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(model.x[p, c] for p in P for c in C),
        sense=pyo.maximize,
    )
    model.pref_con = pyo.Constraint(
        P, C, rule=lambda m, p, c: m.x[p, c] <= pref[p][c]
    )
    model.part_con = pyo.Constraint(
        P, rule=lambda m, p: sum(m.x[p, c] for c in C) <= 1
    )
    model.car_con = pyo.Constraint(
        C, rule=lambda m, c: sum(m.x[p, c] for p in P) <= 1
    )
    Highs().solve(model)
    obj_val = float(pyo.value(model.obj))
    return {"objective": obj_val, "status": "optimal"}