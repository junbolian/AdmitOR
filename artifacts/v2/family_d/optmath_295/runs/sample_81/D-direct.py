import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    crate_weight = params["crate_weight"]
    truck_capacity = params["truck_capacity"]
    num_crates = params["num_crates"]
    num_trucks = params["num_trucks"]

    model = pyo.ConcreteModel()
    model.C = pyo.RangeSet(1, num_crates)
    model.T = pyo.RangeSet(1, num_trucks)

    model.x = pyo.Var(model.C, model.T, domain=pyo.Binary)
    model.y = pyo.Var(model.T, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(model.y[t] for t in model.T),
        sense=pyo.minimize,
    )

    def assign_rule(m, c):
        return sum(m.x[c, t] for t in m.T) == 1

    model.assign = pyo.Constraint(model.C, rule=assign_rule)

    def cap_rule(m, t):
        return (
            sum(crate_weight * m.x[c, t] for c in m.C)
            <= truck_capacity * m.y[t]
        )

    model.cap = pyo.Constraint(model.T, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}