import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    weights = params["resource_weights"]
    capacity = params["facility_capacity"]
    resources = range(7)
    facilities = range(7)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(resources, facilities, domain=pyo.Binary)
    model.y = pyo.Var(facilities, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(model.y[j] for j in facilities),
        sense=pyo.minimize,
    )

    def assign_rule(m, i):
        return sum(m.x[i, j] for j in facilities) == 1

    model.assign = pyo.Constraint(resources, rule=assign_rule)

    def cap_rule(m, j):
        return sum(weights[i] * m.x[i, j] for i in resources) <= capacity * m.y[j]

    model.capacity_con = pyo.Constraint(facilities, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}