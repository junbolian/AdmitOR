import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    preference = params["preference"]
    n_participants = len(preference)
    n_cars = len(preference[0]) if n_participants > 0 else 0

    model = pyo.ConcreteModel()
    model.participants = pyo.RangeSet(0, n_participants - 1)
    model.cars = pyo.RangeSet(0, n_cars - 1)
    model.assign = pyo.Var(model.participants, model.cars, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(mdl.assign[p, c] for p in mdl.participants for c in mdl.cars)

    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def participant_limit(mdl, p):
        return sum(mdl.assign[p, c] for c in mdl.cars) <= 1

    model.participant_con = pyo.Constraint(model.participants, rule=participant_limit)

    def car_limit(mdl, c):
        return sum(mdl.assign[p, c] for p in mdl.participants) <= 1

    model.car_con = pyo.Constraint(model.cars, rule=car_limit)

    def interest_limit(mdl, p, c):
        return mdl.assign[p, c] <= preference[p][c]

    model.interest_con = pyo.Constraint(model.participants, model.cars, rule=interest_limit)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}