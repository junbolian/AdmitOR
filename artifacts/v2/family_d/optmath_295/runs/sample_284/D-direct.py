import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    participants = range(5)
    cars = range(4)

    model.assign = pyo.Var(participants, cars, domain=pyo.Binary)

    model.max_assign = pyo.Objective(
        expr=sum(model.assign[p, c] for p in participants for c in cars),
        sense=pyo.maximize,
    )

    model.one_car = pyo.ConstraintList()
    for p in participants:
        model.one_car.add(sum(model.assign[p, c] for c in cars) <= 1)

    model.one_part = pyo.ConstraintList()
    for c in cars:
        model.one_part.add(sum(model.assign[p, c] for p in participants) <= 1)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.max_assign))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}