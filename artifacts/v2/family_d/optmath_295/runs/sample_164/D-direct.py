import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    participants = range(7)
    cars = range(7)
    pref = params["preference_value"]

    def pref_at(i, j):
        if isinstance(pref, dict):
            if (i, j) in pref:
                return pref[(i, j)]
            return pref[i][j]
        first = pref[0]
        if isinstance(first, (list, tuple, dict)):
            return pref[i][j]
        return pref[i * 7 + j]

    model.x = pyo.Var(participants, cars, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(model.x[i, j] for i in participants for j in cars),
        sense=pyo.maximize,
    )
    model.pref_con = pyo.ConstraintList()
    for i in participants:
        for j in cars:
            model.pref_con.add(model.x[i, j] <= pref_at(i, j))
    model.part_con = pyo.ConstraintList()
    for i in participants:
        model.part_con.add(sum(model.x[i, j] for j in cars) <= 1)
    model.car_con = pyo.ConstraintList()
    for j in cars:
        model.car_con.add(sum(model.x[i, j] for i in participants) <= 1)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}