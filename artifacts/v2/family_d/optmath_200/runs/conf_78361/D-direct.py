import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    assignment_value = params["assignment_value"]
    participant_capacity = params["participant_capacity"]
    car_capacity = params["car_capacity"]
    preference = params["preference"]

    num_participants = 5
    num_cars = 5

    model = pyo.ConcreteModel()
    model.participants = pyo.RangeSet(0, num_participants - 1)
    model.cars = pyo.RangeSet(0, num_cars - 1)
    model.assign = pyo.Var(model.participants, model.cars, domain=pyo.Binary)

    def objective_rule(mdl):
        return assignment_value * sum(
            preference[i][j] * mdl.assign[i, j]
            for i in mdl.participants
            for j in mdl.cars
        )
    model.assignment_objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def participant_limit_rule(mdl, i):
        return sum(mdl.assign[i, j] for j in mdl.cars) <= participant_capacity
    model.participant_limit = pyo.Constraint(model.participants, rule=participant_limit_rule)

    def car_limit_rule(mdl, j):
        return sum(mdl.assign[i, j] for i in mdl.participants) <= car_capacity
    model.car_limit = pyo.Constraint(model.cars, rule=car_limit_rule)

    def preference_rule(mdl, i, j):
        return mdl.assign[i, j] <= preference[i][j]
    model.preference_limit = pyo.Constraint(model.participants, model.cars, rule=preference_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.assignment_objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}