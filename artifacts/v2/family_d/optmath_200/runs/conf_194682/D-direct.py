import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    package_weight = params["package_weight"]
    truck_capacity = params["truck_capacity"]
    n_packages = 10
    n_trucks = 10

    model = pyo.ConcreteModel()
    model.packages = pyo.RangeSet(n_packages)
    model.trucks = pyo.RangeSet(n_trucks)

    model.assign = pyo.Var(model.packages, model.trucks, domain=pyo.Binary)
    model.used = pyo.Var(model.trucks, domain=pyo.Binary)

    def one_truck_rule(mdl, i):
        return sum(mdl.assign[i, j] for j in mdl.trucks) == 1
    model.one_truck = pyo.Constraint(model.packages, rule=one_truck_rule)

    def capacity_rule(mdl, j):
        return (
            sum(package_weight * mdl.assign[i, j] for i in mdl.packages)
            <= truck_capacity * mdl.used[j]
        )
    model.capacity = pyo.Constraint(model.trucks, rule=capacity_rule)

    model.objective = pyo.Objective(
        expr=sum(model.used[j] for j in model.trucks), sense=pyo.minimize
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}