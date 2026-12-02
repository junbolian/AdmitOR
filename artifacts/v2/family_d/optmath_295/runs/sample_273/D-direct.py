import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    preference_matrix = params["preference_matrix"]
    participant_capacity = params["participant_capacity"]
    car_capacity = params["car_capacity"]
    num_participants = len(preference_matrix)
    num_cars = len(preference_matrix[0])
    model = pyo.ConcreteModel()
    model.participants = pyo.RangeSet(0, num_participants - 1)
    model.cars = pyo.RangeSet(0, num_cars - 1)
    model.assign = pyo.Var(model.participants, model.cars, domain=pyo.Binary)
    def objective_rule(mod):
        return sum(mod.assign[p, c] for p in mod.participants for c in mod.cars)
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)
    def preference_constraint(mod, p, c):
        return mod.assign[p, c] <= preference_matrix[p][c]
    model.preference_limit = pyo.Constraint(model.participants, model.cars, rule=preference_constraint)
    def participant_constraint(mod, p):
        return sum(mod.assign[p, c] for c in mod.cars) <= participant_capacity[p]
    model.participant_limit = pyo.Constraint(model.participants, rule=participant_constraint)
    def car_constraint(mod, c):
        return sum(mod.assign[p, c] for p in mod.participants) <= car_capacity[c]
    model.car_limit = pyo.Constraint(model.cars, rule=car_constraint)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}