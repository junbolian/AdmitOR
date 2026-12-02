import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    preference = params["preference"]
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 3)
    model.J = pyo.RangeSet(0, 3)
    model.x = pyo.Var(model.I, model.J, within=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(model.x[i, j] for i in model.I for j in model.J),
        sense=pyo.maximize
    )

    def pref_con_rule(mdl, i, j):
        return mdl.x[i, j] <= preference[i][j]
    model.pref_con = pyo.Constraint(model.I, model.J, rule=pref_con_rule)

    def part_con_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= 1
    model.part_con = pyo.Constraint(model.I, rule=part_con_rule)

    def car_con_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) <= 1
    model.car_con = pyo.Constraint(model.J, rule=car_con_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}