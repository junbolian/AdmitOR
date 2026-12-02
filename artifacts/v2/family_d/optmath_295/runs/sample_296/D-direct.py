import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    preferences = params["preferences"]
    n_participants = 6
    n_cars = 6

    model = pyo.ConcreteModel()
    model.participants = pyo.RangeSet(0, n_participants - 1)
    model.cars = pyo.RangeSet(0, n_cars - 1)
    model.x = pyo.Var(model.participants, model.cars, domain=pyo.Binary)

    def pref_rule(mdl, i, j):
        return mdl.x[i, j] <= preferences[i][j]
    model.pref_con = pyo.Constraint(model.participants, model.cars, rule=pref_rule)

    def part_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.cars) <= 1
    model.part_con = pyo.Constraint(model.participants, rule=part_rule)

    def car_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.participants) <= 1
    model.car_con = pyo.Constraint(model.cars, rule=car_rule)

    def obj_rule(mdl):
        return sum(mdl.x[i, j] for i in mdl.participants for j in mdl.cars)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}