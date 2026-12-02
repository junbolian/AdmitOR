import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    participants = range(7)
    cars = range(7)
    model.assign = pyo.Var(participants, cars, domain=pyo.Binary)

    pref = params["preference"]
    part_cap = params["participant_capacity"]
    car_cap = params["car_capacity"]
    assign_val = params["assignment_value"]

    def objective_rule(mdl):
        return assign_val * sum(mdl.assign[p, c] for p in participants for c in cars)
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def participant_cap_rule(mdl, p):
        return sum(mdl.assign[p, c] for c in cars) <= part_cap[p]
    model.participant_cap = pyo.Constraint(participants, rule=participant_cap_rule)

    def car_cap_rule(mdl, c):
        return sum(mdl.assign[p, c] for p in participants) <= car_cap[c]
    model.car_cap = pyo.Constraint(cars, rule=car_cap_rule)

    def preference_rule(mdl, p, c):
        return mdl.assign[p, c] <= pref[p][c]
    model.preference_con = pyo.Constraint(participants, cars, rule=preference_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}