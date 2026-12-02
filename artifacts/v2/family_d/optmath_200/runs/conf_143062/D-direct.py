import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenue = params["revenue"]
    demand = params["demand"]
    flight_capacity = params["flight_capacity"]

    model = pyo.ConcreteModel()
    packages = range(21)
    flights = range(18)

    model.Sell = pyo.Var(packages, domain=pyo.NonNegativeIntegers)

    model.obj = pyo.Objective(
        expr=sum(revenue[p] * model.Sell[p] for p in packages),
        sense=pyo.maximize,
    )

    def demand_rule(mod, p):
        return mod.Sell[p] <= demand[p]

    model.demand_con = pyo.Constraint(packages, rule=demand_rule)

    flight_packages = [
        [0, 2, 4, 7, 11, 12, 16, 17, 19],
        [0, 1, 7, 9, 10, 11, 15, 20],
        [0, 1, 3, 4, 7, 11, 13, 15, 17, 19],
        [6, 7, 9, 15, 16, 17, 18, 19],
        [2, 3, 4, 5, 7, 11, 12, 13, 15, 16, 17, 19, 20],
        [0, 1, 3, 4, 5, 6, 8, 9, 10, 12, 14, 18],
        [1, 4, 5, 7, 8, 10, 13, 14, 16, 17, 18, 19, 20],
        [0, 1, 2, 4, 8, 9, 11, 13, 14, 15, 16, 17, 18, 19, 20],
        [0, 5, 9, 10, 12, 14, 15, 16, 20],
        [2, 4, 5, 6, 7, 8, 9, 10, 11, 16, 18, 19],
        [2, 6, 12, 15, 17, 18],
        [1, 10, 13, 14, 15, 19],
        [1, 2, 4, 5, 6, 8, 9, 11, 13, 14, 17, 18, 20],
        [0, 1, 4, 5, 7, 8, 9, 10, 14, 16, 17, 19],
        [0, 1, 2, 3, 7, 9, 11, 14, 16, 18, 19],
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 13, 15, 19],
        [2, 6, 8, 9, 12, 13, 16, 17, 19, 20],
        [1, 2, 3, 6, 7, 10, 11, 14, 18],
    ]

    def flight_rule(mod, f):
        return sum(mod.Sell[p] for p in flight_packages[f]) <= flight_capacity[f]

    model.flight_con = pyo.Constraint(flights, rule=flight_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}