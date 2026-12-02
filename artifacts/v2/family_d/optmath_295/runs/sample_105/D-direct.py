import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenue = params["revenue"]
    demand_limit = params["demand_limit"]
    seat_capacity = params["seat_capacity"]
    leg_packages = [
        [1, 2, 3, 5, 7, 8, 9, 12, 13, 14, 16, 19, 21],
        [3, 4, 5, 6, 9, 14, 16, 17, 18, 20],
        [0, 2, 3, 4, 5, 6, 8, 9, 11, 12, 13, 14, 15, 18, 19, 20, 21],
        [4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 16, 18, 19, 21],
        [3, 4, 8, 9, 10, 12, 15],
        [0, 1, 2, 3, 4, 5, 6, 9, 10, 14, 16, 17, 18, 19, 20, 21],
        [0, 5, 7, 8, 10, 11, 14, 17, 18, 20],
        [0, 7, 10, 12, 13, 18, 19, 20, 21],
        [3, 7, 8, 9, 10, 13, 15, 17, 19, 20],
        [0, 3, 5, 6, 9, 10, 11, 14, 15, 16],
        [0, 1, 5, 6, 9, 11, 12, 19, 20],
        [2, 6, 9, 10, 12, 14, 15, 16, 18, 19],
        [0, 1, 2, 3, 5, 8, 9, 10, 12, 15, 17, 18, 19, 21],
        [0, 1, 4, 5, 8, 9, 11, 15, 16, 17, 18],
        [5, 6, 8, 11, 12, 14, 15, 16],
        [1, 3, 10, 12, 13, 15, 16, 18],
        [1, 4, 5, 6, 7, 8, 11, 12, 15, 18, 20, 21],
        [4, 6, 7, 8, 11, 12, 13, 14, 17, 19, 20, 21],
        [4, 8, 10, 11, 12, 16, 20],
        [1, 2, 6, 7, 8, 9, 10, 11, 12, 14, 16, 20, 21],
    ]
    model = pyo.ConcreteModel()
    P = range(22)
    L = range(20)
    model.x = pyo.Var(P, domain=pyo.NonNegativeIntegers)
    def demand_rule(mod, p):
        return mod.x[p] <= demand_limit[p]
    model.demand = pyo.Constraint(P, rule=demand_rule)
    def capacity_rule(mod, ell):
        return sum(mod.x[p] for p in leg_packages[ell]) <= seat_capacity[ell]
    model.capacity = pyo.Constraint(L, rule=capacity_rule)
    model.obj = pyo.Objective(expr=sum(revenue[p] * model.x[p] for p in P), sense=pyo.maximize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}