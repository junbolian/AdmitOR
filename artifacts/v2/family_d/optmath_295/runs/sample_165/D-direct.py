import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n_participants = int(params["participant_count"])
    n_cars = int(params["car_count"])
    participants = range(n_participants)
    cars = range(n_cars)

    p0_c1 = params["participant_0_pref_car_1"]
    p1_c5 = params["participant_1_pref_car_5"]
    p2_c3 = params["participant_2_pref_car_3"]
    p4_c1 = params["participant_4_pref_car_1"]
    p4_c4 = params["participant_4_pref_car_4"]
    p4_c5 = params["participant_4_pref_car_5"]
    p5_c4 = params["participant_5_pref_car_4"]

    preference = {(p, c): 0 for p in participants for c in cars}
    if 0 < n_participants and 1 < n_cars:
        preference[0, 1] = p0_c1
    if 1 < n_participants and 5 < n_cars:
        preference[1, 5] = p1_c5
    if 2 < n_participants and 3 < n_cars:
        preference[2, 3] = p2_c3
    if 4 < n_participants and 1 < n_cars:
        preference[4, 1] = p4_c1
    if 4 < n_participants and 4 < n_cars:
        preference[4, 4] = p4_c4
    if 4 < n_participants and 5 < n_cars:
        preference[4, 5] = p4_c5
    if 5 < n_participants and 4 < n_cars:
        preference[5, 4] = p5_c4

    model.assign = pyo.Var(participants, cars, domain=pyo.Binary)

    def objective_rule(m):
        return sum(m.assign[p, c] for p in participants for c in cars)

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def participant_limit(m, p):
        return sum(m.assign[p, c] for c in cars) <= 1

    model.participant_limit = pyo.Constraint(participants, rule=participant_limit)

    def car_limit(m, c):
        return sum(m.assign[p, c] for p in participants) <= 1

    model.car_limit = pyo.Constraint(cars, rule=car_limit)

    def preference_limit(m, p, c):
        return m.assign[p, c] <= preference[p, c]

    model.preference_limit = pyo.Constraint(participants, cars, rule=preference_limit)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}