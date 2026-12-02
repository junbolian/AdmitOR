import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_participants = params["num_participants"]
    num_cars = params["num_cars"]
    assignment_value = params["assignment_value"]
    participant_capacity = params["participant_capacity"]
    car_capacity = params["car_capacity"]
    preference_matrix = params["preference_matrix"]

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, num_participants - 1)
    model.C = pyo.RangeSet(0, num_cars - 1)
    model.x = pyo.Var(model.P, model.C, domain=pyo.Binary)

    def objective_rule(mdl):
        return assignment_value * sum(mdl.x[p, c] for p in mdl.P for c in mdl.C)

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def preference_rule(mdl, p, c):
        return mdl.x[p, c] <= preference_matrix[p][c]

    model.preference = pyo.Constraint(model.P, model.C, rule=preference_rule)

    def participant_limit_rule(mdl, p):
        return sum(mdl.x[p, c] for c in mdl.C) <= participant_capacity

    model.participant_limit = pyo.Constraint(model.P, rule=participant_limit_rule)

    def car_limit_rule(mdl, c):
        return sum(mdl.x[p, c] for p in mdl.P) <= car_capacity

    model.car_limit = pyo.Constraint(model.C, rule=car_limit_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}