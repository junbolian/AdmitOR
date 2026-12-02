import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    participants = params["participants"]
    cars = params["cars"]
    participant_capacity = params["participant_capacity"]
    car_capacity = params["car_capacity"]
    preference = params["preference"]

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, participants - 1)
    model.C = pyo.RangeSet(0, cars - 1)
    model.x = pyo.Var(model.P, model.C, domain=pyo.Binary)

    def obj_rule(m):
        return sum(m.x[p, c] for p in m.P for c in m.C)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def pref_rule(m, p, c):
        return m.x[p, c] <= preference[p][c]
    model.pref_con = pyo.Constraint(model.P, model.C, rule=pref_rule)

    def part_cap_rule(m, p):
        return sum(m.x[p, c] for c in m.C) <= participant_capacity
    model.part_cap = pyo.Constraint(model.P, rule=part_cap_rule)

    def car_cap_rule(m, c):
        return sum(m.x[p, c] for p in m.P) <= car_capacity
    model.car_cap = pyo.Constraint(model.C, rule=car_cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}