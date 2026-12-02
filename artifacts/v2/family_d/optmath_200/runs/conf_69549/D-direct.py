import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenue = params["revenue"]
    demand = params["demand"]
    flight_capacity = params["flight_capacity"]

    model = pyo.ConcreteModel()

    P = range(10)
    F = range(7)

    model.x = pyo.Var(P, domain=pyo.NonNegativeIntegers)

    def demand_rule(mdl, p):
        return mdl.x[p] <= demand[p]
    model.demand_limit = pyo.Constraint(P, rule=demand_rule)

    flight_packages = [
        [0, 1, 2, 3, 6, 7, 9],
        [0, 1, 4, 6],
        [1, 5, 8, 9],
        [0, 1, 4, 8],
        [1, 3, 4],
        [0, 2, 5],
        [2, 3, 4, 7, 8],
    ]

    def capacity_rule(mdl, f):
        return sum(mdl.x[p] for p in flight_packages[f]) <= flight_capacity[f]
    model.capacity_limit = pyo.Constraint(F, rule=capacity_rule)

    def obj_rule(mdl):
        return sum(revenue[p] * mdl.x[p] for p in P)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}