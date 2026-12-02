import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    coeff = params["objective_coefficient"]
    participants = range(7)
    cars = range(8)
    valid = [
        (0, 1), (0, 6), (0, 7),
        (1, 3),
        (2, 1), (2, 2), (2, 4),
        (3, 0),
        (4, 2), (4, 4), (4, 5),
        (6, 0), (6, 1), (6, 2), (6, 3), (6, 5),
    ]
    model.assign = pyo.Var(valid, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=coeff * sum(model.assign[p, c] for p, c in valid),
        sense=pyo.maximize,
    )

    def participant_limit_rule(mdl, p):
        terms = [mdl.assign[pp, c] for pp, c in valid if pp == p]
        if not terms:
            return pyo.Constraint.Feasible
        return sum(terms) <= 1

    def car_limit_rule(mdl, c):
        terms = [mdl.assign[p, cc] for p, cc in valid if cc == c]
        if not terms:
            return pyo.Constraint.Feasible
        return sum(terms) <= 1

    model.participant_limit = pyo.Constraint(participants, rule=participant_limit_rule)
    model.car_limit = pyo.Constraint(cars, rule=car_limit_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or solver failed"}
    return {"objective": obj_val, "status": "optimal"}