import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    pairs = [
        (0, 0), (0, 6),
        (1, 5),
        (2, 3), (2, 6),
        (3, 3), (3, 6),
        (4, 1), (4, 2), (4, 3),
        (5, 1), (5, 2), (5, 4), (5, 5),
    ]
    model.x = pyo.Var(pairs, domain=pyo.Binary)
    model.pref_con = pyo.Constraint(
        pairs,
        rule=lambda mdl, p, c: mdl.x[p, c] <= params[f"pref_{p}_{c}"],
    )
    model.part_cap = pyo.Constraint(
        range(6),
        rule=lambda mdl, p: sum(mdl.x[p, c] for pp, c in pairs if pp == p)
        <= params["participant_capacity"],
    )
    model.car_cap = pyo.Constraint(
        range(7),
        rule=lambda mdl, c: sum(mdl.x[p, c] for p, cc in pairs if cc == c)
        <= params["car_capacity"],
    )
    model.obj = pyo.Objective(
        expr=params["assignment_value"] * sum(model.x[p, c] for p, c in pairs),
        sense=pyo.maximize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}