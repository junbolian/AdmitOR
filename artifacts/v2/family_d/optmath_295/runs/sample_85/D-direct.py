import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    num_p = int(params["num_participants"])
    num_c = int(params["num_cars"])
    participants = range(num_p)
    cars = range(num_c)

    preference = {(p, c): 0 for p in participants for c in cars}
    preference[0, 2] = params["pref_0_2"]
    preference[0, 5] = params["pref_0_5"]
    preference[1, 0] = params["pref_1_0"]
    preference[1, 1] = params["pref_1_1"]
    preference[1, 3] = params["pref_1_3"]
    preference[2, 0] = params["pref_2_0"]
    preference[2, 2] = params["pref_2_2"]
    preference[3, 1] = params["pref_3_1"]
    preference[3, 3] = params["pref_3_3"]
    preference[3, 4] = params["pref_3_4"]
    preference[5, 0] = params["pref_5_0"]
    preference[5, 3] = params["pref_5_3"]
    # Participant 4 is an all-zero preference row; read the sentinel only if supplied.
    if "pref_4_none" in params:
        _ = params["pref_4_none"]

    part_cap = params["participant_capacity"]
    car_cap = params["car_capacity"]
    assign_coeff = params["assignment_coefficient"]

    model.assign = pyo.Var(participants, cars, domain=pyo.Binary)

    def preference_rule(mdl, p, c):
        return mdl.assign[p, c] <= preference[p, c]

    model.preference_limit = pyo.Constraint(participants, cars, rule=preference_rule)

    def participant_rule(mdl, p):
        return sum(mdl.assign[p, c] for c in cars) <= part_cap

    model.participant_limit = pyo.Constraint(participants, rule=participant_rule)

    def car_rule(mdl, c):
        return sum(mdl.assign[p, c] for p in participants) <= car_cap

    model.car_limit = pyo.Constraint(cars, rule=car_rule)

    def objective_rule(mdl):
        return assign_coeff * sum(mdl.assign[p, c] for p in participants for c in cars)

    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}