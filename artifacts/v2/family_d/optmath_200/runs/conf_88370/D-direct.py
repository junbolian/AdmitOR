import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n_participants = params["num_participants"]
    n_cars = params["num_cars"]
    participants = range(n_participants)
    cars = range(n_cars)
    preferences = [params[f"preference_{i}"] for i in participants]

    model.assign = pyo.Var(participants, cars, domain=pyo.Binary)

    def objective_rule(mod):
        return sum(mod.assign[p, c] for p in participants for c in cars)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def participant_limit(mod, p):
        return sum(mod.assign[p, c] for c in cars) <= 1
    model.participant_limit = pyo.Constraint(participants, rule=participant_limit)

    def car_limit(mod, c):
        return sum(mod.assign[p, c] for p in participants) <= 1
    model.car_limit = pyo.Constraint(cars, rule=car_limit)

    def preference_limit(mod, p, c):
        return mod.assign[p, c] <= preferences[p][c]
    model.preference_limit = pyo.Constraint(participants, cars, rule=preference_limit)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}