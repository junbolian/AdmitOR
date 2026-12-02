import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    package_weights = params["package_weights"]
    truck_capacity = params["truck_capacity"]
    num_available_trucks = params["num_available_trucks"]
    num_packages = len(package_weights)

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, num_packages - 1)
    model.T = pyo.RangeSet(0, num_available_trucks - 1)
    model.x = pyo.Var(model.P, model.T, domain=pyo.Binary)
    model.y = pyo.Var(model.T, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(mod.y[t] for t in mod.T)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(mod, p):
        return sum(mod.x[p, t] for t in mod.T) == 1
    model.assign = pyo.Constraint(model.P, rule=assign_rule)

    def capacity_rule(mod, t):
        return sum(package_weights[p] * mod.x[p, t] for p in mod.P) <= truck_capacity * mod.y[t]
    model.capacity = pyo.Constraint(model.T, rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}