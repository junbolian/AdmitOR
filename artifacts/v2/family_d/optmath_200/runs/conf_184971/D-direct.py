import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    items = range(7)
    containers = range(7)
    weights = params["item_weights"]
    capacity = params["container_capacity"]

    model.x = pyo.Var(items, containers, domain=pyo.Binary)
    model.y = pyo.Var(containers, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(model.y[j] for j in containers),
        sense=pyo.minimize,
    )

    def assign_rule(mod, i):
        return sum(mod.x[i, j] for j in containers) == 1

    model.assign_con = pyo.Constraint(items, rule=assign_rule)

    def cap_rule(mod, j):
        return sum(weights[i] * mod.x[i, j] for i in items) <= capacity * mod.y[j]

    model.cap_con = pyo.Constraint(containers, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}