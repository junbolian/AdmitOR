import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    participant_preferences = params["participant_preferences"]
    max_assignments_per_participant = params["max_assignments_per_participant"]
    max_participants_per_car = params["max_participants_per_car"]
    objective_coefficients = params["objective_coefficients"]

    n_participants = 5
    n_cars = 4

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, n_participants - 1)
    model.C = pyo.RangeSet(0, n_cars - 1)
    model.x = pyo.Var(model.P, model.C, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(
            objective_coefficients[p][c] * mdl.x[p, c]
            for p in mdl.P for c in mdl.C
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def pref_rule(mdl, p, c):
        return mdl.x[p, c] <= participant_preferences[p][c]
    model.pref_con = pyo.Constraint(model.P, model.C, rule=pref_rule)

    def part_cap_rule(mdl, p):
        return sum(mdl.x[p, c] for c in mdl.C) <= max_assignments_per_participant[p]
    model.part_cap_con = pyo.Constraint(model.P, rule=part_cap_rule)

    def car_cap_rule(mdl, c):
        return sum(mdl.x[p, c] for p in mdl.P) <= max_participants_per_car[c]
    model.car_cap_con = pyo.Constraint(model.C, rule=car_cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}