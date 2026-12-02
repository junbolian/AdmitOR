import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    participants = range(5)
    cars = range(5)
    prefs = [
        params["preference_p0"],
        params["preference_p1"],
        params["preference_p2"],
        params["preference_p3"],
        params["preference_p4"],
    ]
    p_caps = [
        params["participant_0_capacity"],
        params["participant_1_capacity"],
        params["participant_2_capacity"],
        params["participant_3_capacity"],
        params["participant_4_capacity"],
    ]
    c_caps = [
        params["car_0_capacity"],
        params["car_1_capacity"],
        params["car_2_capacity"],
        params["car_3_capacity"],
        params["car_4_capacity"],
    ]
    weight = params["objective_weight_per_assignment"]

    model.x = pyo.Var(participants, cars, domain=pyo.Binary)

    def obj_rule(mdl):
        return weight * sum(mdl.x[p, c] for p in participants for c in cars)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def pref_rule(mdl, p, c):
        return mdl.x[p, c] <= prefs[p][c]

    model.pref_con = pyo.Constraint(participants, cars, rule=pref_rule)

    def p_cap_rule(mdl, p):
        return sum(mdl.x[p, c] for c in cars) <= p_caps[p]

    model.p_cap_con = pyo.Constraint(participants, rule=p_cap_rule)

    def c_cap_rule(mdl, c):
        return sum(mdl.x[p, c] for p in participants) <= c_caps[c]

    model.c_cap_con = pyo.Constraint(cars, rule=c_cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}