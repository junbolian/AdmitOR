import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenue = params["revenue"]
    demand = params["demand"]
    capacity = params["capacity"]

    model = pyo.ConcreteModel()

    packages = range(11)
    legs = range(7)

    model.x = pyo.Var(packages, domain=pyo.NonNegativeIntegers)

    def demand_rule(m, p):
        return m.x[p] <= demand[p]
    model.demand_con = pyo.Constraint(packages, rule=demand_rule)

    leg_pkgs = [
        [0, 8, 10],
        [1, 2, 4, 5, 6, 8, 9],
        [2, 3, 5, 6, 7, 8],
        [2, 6, 7, 8, 10],
        [1, 2, 9, 10],
        [2, 4, 5, 6, 8, 9],
        [0, 1, 3, 4, 5, 7, 8, 9],
    ]

    def cap_rule(m, l):
        return sum(m.x[p] for p in leg_pkgs[l]) <= capacity[l]
    model.cap_con = pyo.Constraint(legs, rule=cap_rule)

    def obj_rule(m):
        return sum(revenue[p] * m.x[p] for p in packages)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}