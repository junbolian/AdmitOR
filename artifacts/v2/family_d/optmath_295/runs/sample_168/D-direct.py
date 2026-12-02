import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    participant_interest = params["participant_interest"]
    max_assignments_per_participant = params["max_assignments_per_participant"]
    max_assignments_per_car = params["max_assignments_per_car"]

    model = pyo.ConcreteModel()
    participants = range(5)
    cars = range(4)

    model.x = pyo.Var(participants, cars, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(model.x[p, c] for p in participants for c in cars),
        sense=pyo.maximize,
    )

    def interest_rule(mdl, p, c):
        return mdl.x[p, c] <= participant_interest[p][c]

    model.interest_con = pyo.Constraint(participants, cars, rule=interest_rule)

    def participant_cap_rule(mdl, p):
        return sum(mdl.x[p, c] for c in cars) <= max_assignments_per_participant

    model.participant_cap = pyo.Constraint(participants, rule=participant_cap_rule)

    def car_cap_rule(mdl, c):
        return sum(mdl.x[p, c] for p in participants) <= max_assignments_per_car

    model.car_cap = pyo.Constraint(cars, rule=car_cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}