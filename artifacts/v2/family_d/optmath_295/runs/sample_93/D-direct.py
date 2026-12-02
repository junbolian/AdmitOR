import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    preferences = params["preferences"]
    participant_capacity = params["participant_capacity"]
    car_capacity = params["car_capacity"]
    model = pyo.ConcreteModel()
    participants = range(8)
    cars = range(7)
    model.x = pyo.Var(participants, cars, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(mod.x[p, c] for p in participants for c in cars)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def pref_rule(mod, p, c):
        return mod.x[p, c] <= preferences[p][c]
    model.pref_con = pyo.Constraint(participants, cars, rule=pref_rule)

    def part_rule(mod, p):
        return sum(mod.x[p, c] for c in cars) <= participant_capacity
    model.part_con = pyo.Constraint(participants, rule=part_rule)

    def car_rule(mod, c):
        return sum(mod.x[p, c] for p in participants) <= car_capacity
    model.car_con = pyo.Constraint(cars, rule=car_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}