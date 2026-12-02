import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    n = 6
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.J = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, model.J, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in model.I for j in model.J),
        sense=pyo.minimize,
    )

    def staff_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) == 1

    model.staff_con = pyo.Constraint(model.I, rule=staff_rule)

    def zone_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) == 1

    model.zone_con = pyo.Constraint(model.J, rule=zone_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}