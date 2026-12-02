import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    car_capacity = params["car_capacity"]
    participant_assignment_limit = params["participant_assignment_limit"]

    model = pyo.ConcreteModel()

    participants = range(7)
    cars = range(6)
    preferences = {
        0: [2],
        1: [0],
        2: [0, 1],
        3: [1],
        4: [1],
        5: [],
        6: [3],
    }
    possible = [(p, c) for p in participants for c in preferences[p]]

    model.assign = pyo.Var(possible, domain=pyo.Binary)

    model.objective = pyo.Objective(
        expr=sum(model.assign[p, c] for (p, c) in possible),
        sense=pyo.maximize,
    )

    def participant_limit_rule(mdl, p):
        terms = [mdl.assign[p, c] for c in preferences[p]]
        if not terms:
            if participant_assignment_limit >= 0:
                return pyo.Constraint.Feasible
            return pyo.Constraint.Infeasible
        return sum(terms) <= participant_assignment_limit

    def car_limit_rule(mdl, c):
        terms = [mdl.assign[p, c] for p in participants if c in preferences[p]]
        if not terms:
            if car_capacity >= 0:
                return pyo.Constraint.Feasible
            return pyo.Constraint.Infeasible
        return sum(terms) <= car_capacity

    model.participant_limit = pyo.Constraint(participants, rule=participant_limit_rule)
    model.car_limit = pyo.Constraint(cars, rule=car_limit_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}