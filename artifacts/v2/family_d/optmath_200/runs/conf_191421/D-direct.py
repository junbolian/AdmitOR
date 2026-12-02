import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    weights = params["package_weights"]
    capacity = params["truck_capacity"]
    max_trucks = params["max_trucks"]
    n_packages = len(weights)

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, n_packages - 1)
    model.T = pyo.RangeSet(0, max_trucks - 1)

    model.x = pyo.Var(model.P, model.T, domain=pyo.Binary)
    model.y = pyo.Var(model.T, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(model.y[t] for t in model.T),
        sense=pyo.minimize,
    )

    def assign_rule(m, p):
        return sum(m.x[p, t] for t in m.T) == 1

    model.assign = pyo.Constraint(model.P, rule=assign_rule)

    def cap_rule(m, t):
        return sum(weights[p] * m.x[p, t] for p in m.P) <= capacity * m.y[t]

    model.cap = pyo.Constraint(model.T, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}