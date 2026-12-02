import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    preference_matrix = params["preference_matrix"]
    participant_capacity = params["participant_capacity"]
    car_capacity = params["car_capacity"]
    assignment_value = params["assignment_value"]

    n_participants = len(preference_matrix)
    n_cars = len(preference_matrix[0]) if n_participants > 0 else 0

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, n_participants - 1)
    model.C = pyo.RangeSet(0, n_cars - 1)
    model.x = pyo.Var(model.P, model.C, domain=pyo.Binary)

    def pref_rule(mod, p, c):
        return mod.x[p, c] <= preference_matrix[p][c]
    model.pref_con = pyo.Constraint(model.P, model.C, rule=pref_rule)

    def part_cap_rule(mod, p):
        return sum(mod.x[p, c] for c in mod.C) <= participant_capacity
    model.part_cap = pyo.Constraint(model.P, rule=part_cap_rule)

    def car_cap_rule(mod, c):
        return sum(mod.x[p, c] for p in mod.P) <= car_capacity
    model.car_cap = pyo.Constraint(model.C, rule=car_cap_rule)

    def obj_rule(mod):
        return assignment_value * sum(mod.x[p, c] for p in mod.P for c in mod.C)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}