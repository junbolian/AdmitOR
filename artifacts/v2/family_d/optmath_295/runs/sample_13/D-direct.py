import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    preference = params["preference"]
    assignment_value = params["assignment_value"]
    model = pyo.ConcreteModel()
    participants = range(6)
    cars = range(6)
    model.x = pyo.Var(participants, cars, domain=pyo.Binary)

    def participant_rule(m, p):
        return sum(m.x[p, c] for c in cars) <= 1
    model.participant_con = pyo.Constraint(participants, rule=participant_rule)

    def car_rule(m, c):
        return sum(m.x[p, c] for p in participants) <= 1
    model.car_con = pyo.Constraint(cars, rule=car_rule)

    def pref_rule(m, p, c):
        return m.x[p, c] <= preference[p][c]
    model.pref_con = pyo.Constraint(participants, cars, rule=pref_rule)

    def obj_rule(m):
        return assignment_value * sum(m.x[p, c] for p in participants for c in cars)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}