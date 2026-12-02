import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n_p = params["num_participants"]
    n_c = params["num_cars"]
    pref = params["preference_weights"]
    part_cap = params["participant_capacity"]
    car_cap = params["car_capacity"]
    assign_val = params["assignment_value"]
    P = range(n_p)
    C = range(n_c)

    model.x = pyo.Var(P, C, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(assign_val * model.x[p, c] for p in P for c in C),
        sense=pyo.maximize,
    )

    model.participant_limit = pyo.Constraint(
        P, rule=lambda m, p: sum(m.x[p, c] for c in C) <= part_cap
    )
    model.car_limit = pyo.Constraint(
        C, rule=lambda m, c: sum(m.x[p, c] for p in P) <= car_cap
    )
    model.preference_limit = pyo.Constraint(
        P, C, rule=lambda m, p, c: m.x[p, c] <= pref[p][c]
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}