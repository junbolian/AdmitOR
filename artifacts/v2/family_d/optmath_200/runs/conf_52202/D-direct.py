import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    participants = [0, 1, 2, 3, 4, 5]
    cars = [0, 1, 2, 3, 4, 5]
    interests = {
        0: [0, 2, 4],
        1: [3],
        2: [0, 1, 3],
        3: [0, 1, 2],
        4: [3, 5],
        5: [1, 2, 3],
    }
    allowed = [(p, c) for p in participants for c in interests[p]]
    model.x = pyo.Var(allowed, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(model.x[p, c] for p, c in allowed), sense=pyo.maximize
    )
    max_per_participant = params["max_assignments_per_participant"]
    max_per_car = params["max_assignments_per_car"]

    def participant_limit(mod, p):
        return sum(mod.x[p, c] for c in interests[p]) <= max_per_participant

    model.participant_limit = pyo.Constraint(participants, rule=participant_limit)

    def car_limit(mod, c):
        interested = [p for p in participants if c in interests[p]]
        return sum(mod.x[p, c] for p in interested) <= max_per_car

    model.car_limit = pyo.Constraint(cars, rule=car_limit)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}