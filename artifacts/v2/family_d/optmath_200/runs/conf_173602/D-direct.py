import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
from pyomo.core.expr.relational_expr import inequality

def solve(params):
    n_participants = params["n_participants"]
    n_cars = params["n_cars"]
    car_capacity = params["car_capacity"]
    participant_capacity = params["participant_capacity"]
    objective_coefficient = params["objective_coefficient"]

    model = pyo.ConcreteModel()
    model.participants = pyo.RangeSet(0, n_participants - 1)
    model.cars = pyo.RangeSet(0, n_cars - 1)
    model.assign = pyo.Var(model.participants, model.cars, domain=pyo.Binary)

    def preference_constraint(mdl, p, c):
        if p == 1 and (c == 1 or c == 2):
            return pyo.Constraint.Skip
        return mdl.assign[p, c] == 0

    model.preference = pyo.Constraint(
        model.participants, model.cars, rule=preference_constraint
    )

    def participant_constraint(mdl, p):
        return inequality(
            None,
            sum(mdl.assign[p, c] for c in mdl.cars),
            participant_capacity,
        )

    model.participant_con = pyo.Constraint(
        model.participants, rule=participant_constraint
    )

    def car_constraint(mdl, c):
        return inequality(
            None,
            sum(mdl.assign[p, c] for p in mdl.participants),
            car_capacity,
        )

    model.car_con = pyo.Constraint(model.cars, rule=car_constraint)

    model.obj = pyo.Objective(
        expr=sum(
            objective_coefficient * model.assign[p, c]
            for p in model.participants
            for c in model.cars
        ),
        sense=pyo.maximize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}