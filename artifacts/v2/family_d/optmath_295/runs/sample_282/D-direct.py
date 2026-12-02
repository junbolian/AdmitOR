import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    num_p = int(params["num_participants"])
    num_c = int(params["num_cars"])
    participants = range(num_p)
    cars = range(num_c)
    pref = {(i, j): params[f"preference_{i}_{j}"] for i in participants for j in cars}
    model.x = pyo.Var(participants, cars, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.x[i, j] for i in participants for j in cars), sense=pyo.maximize)
    model.part_con = pyo.Constraint(participants, rule=lambda m, i: sum(m.x[i, j] for j in cars) <= 1)
    model.car_con = pyo.Constraint(cars, rule=lambda m, j: sum(m.x[i, j] for i in participants) <= 1)
    model.pref_con = pyo.Constraint(participants, cars, rule=lambda m, i, j: m.x[i, j] <= pref[i, j])
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}