import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenue = params["revenue"]
    demand = params["demand"]
    flight_capacity = params["flight_capacity"]

    model = pyo.ConcreteModel()
    packages = range(17)
    model.x = pyo.Var(packages, domain=pyo.NonNegativeIntegers)

    def demand_rule(mod, p):
        return mod.x[p] <= demand[p]
    model.demand_con = pyo.Constraint(packages, rule=demand_rule)

    leg_pkgs = [
        [0, 1, 5, 6, 11, 15, 16],
        [1, 8, 16],
        [0, 2, 3, 8, 11, 16],
        [4, 5, 6, 7, 13, 16],
        [1, 2, 4, 5, 6, 8, 11, 12, 13],
    ]

    def flight_rule(mod, ell):
        return sum(mod.x[p] for p in leg_pkgs[ell]) <= flight_capacity[ell]
    model.flight_con = pyo.Constraint(range(5), rule=flight_rule)

    def obj_rule(mod):
        return sum(revenue[p] * mod.x[p] for p in packages)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}