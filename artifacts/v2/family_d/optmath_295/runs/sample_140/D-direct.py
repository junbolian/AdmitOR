import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    participants = range(6)
    cars = range(6)
    pref = {(p, c): 0 for p in participants for c in cars}
    pref[0, 5] = params["pref_p0_c5"]
    pref[1, 2] = params["pref_p1_c2"]
    pref[1, 3] = params["pref_p1_c3"]
    pref[2, 4] = params["pref_p2_c4"]
    for c in cars:
        pref[3, c] = params["pref_zero_p3"]
        pref[4, c] = params["pref_zero_p4"]
        pref[5, c] = params["pref_zero_p5"]
    assignment_value = params["assignment_value"]
    model.x = pyo.Var(participants, cars, within=pyo.Binary)
    def obj_rule(mod):
        return assignment_value * sum(mod.x[p, c] for p in participants for c in cars)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)
    def participant_limit(mod, p):
        return sum(mod.x[p, c] for c in cars) <= 1
    model.participant_con = pyo.Constraint(participants, rule=participant_limit)
    def car_limit(mod, c):
        return sum(mod.x[p, c] for p in participants) <= 1
    model.car_con = pyo.Constraint(cars, rule=car_limit)
    def pref_limit(mod, p, c):
        return mod.x[p, c] <= pref[p, c]
    model.pref_con = pyo.Constraint(participants, cars, rule=pref_limit)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}