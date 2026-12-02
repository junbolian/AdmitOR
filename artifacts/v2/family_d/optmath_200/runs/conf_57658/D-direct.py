import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    pref_p0_c0 = params["pref_p0_c0"]
    pref_p0_c1 = params["pref_p0_c1"]
    pref_p1_c4 = params["pref_p1_c4"]
    pref_p2_none = params["pref_p2_none"]
    pref_p3_none = params["pref_p3_none"]
    pref_p4_c0 = params["pref_p4_c0"]
    pref_p4_c2 = params["pref_p4_c2"]
    participant_capacity = params["participant_capacity"]
    car_capacity = params["car_capacity"]

    participants = range(5)
    cars = range(5)
    interest = {(p, c): 0 for p in participants for c in cars}
    interest[0, 0] = pref_p0_c0
    interest[0, 1] = pref_p0_c1
    interest[1, 4] = pref_p1_c4
    interest[4, 0] = pref_p4_c0
    interest[4, 2] = pref_p4_c2

    model = pyo.ConcreteModel()
    model.x = pyo.Var(participants, cars, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(mod.x[p, c] for p in participants for c in cars)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def participant_rule(mod, p):
        return sum(mod.x[p, c] for c in cars) <= participant_capacity
    model.participant_con = pyo.Constraint(participants, rule=participant_rule)

    def car_rule(mod, c):
        return sum(mod.x[p, c] for p in participants) <= car_capacity
    model.car_con = pyo.Constraint(cars, rule=car_rule)

    def interest_rule(mod, p, c):
        return mod.x[p, c] <= interest[p, c]
    model.interest_con = pyo.Constraint(participants, cars, rule=interest_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}