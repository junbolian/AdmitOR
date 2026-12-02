import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenue = params["revenue"]
    demand_limit = params["demand_limit"]
    route_capacity = params["route_capacity"]
    model = pyo.ConcreteModel()
    compatible = [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 15, 16, 17, 18, 19, 20, 21],
        [1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 22],
        [2, 3, 4, 8, 9, 11, 12, 13, 15, 17, 18, 20, 21],
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22],
        [1, 3, 4, 5, 7, 8, 9, 10, 13, 14, 15, 17, 18, 20, 21, 22],
        [0, 1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 16, 17, 18, 20, 21, 22],
        [0, 1, 2, 3, 4, 5, 6, 8, 9, 13, 15, 16, 17, 18, 19, 21, 22],
        [0, 1, 2, 5, 7, 8, 10, 12, 14, 16, 19, 20, 21, 22],
        [2, 3, 4, 5, 6, 7, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22],
        [0, 1, 5, 6, 7, 8, 9, 10, 13, 14, 15, 17, 18, 19, 20],
        [0, 1, 2, 3, 4, 6, 8, 9, 10, 12, 13, 14, 15, 16, 17, 22],
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21],
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22],
        [0, 1, 2, 6, 7, 8, 10, 11, 13, 15, 16, 17, 18, 19, 20, 22],
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22]
    ]
    package_routes = [[] for _ in range(23)]
    for r in range(15):
        for p in compatible[r]:
            package_routes[p].append(r)
    pairs = [(p, r) for r in range(15) for p in compatible[r]]
    model.x = pyo.Var(pairs, domain=pyo.NonNegativeIntegers)
    def obj_rule(mdl):
        total = 0
        for p in range(23):
            units = sum(mdl.x[p, r] for r in package_routes[p])
            total += revenue[p] * units
        return total
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)
    def demand_rule(mdl, p):
        return sum(mdl.x[p, r] for r in package_routes[p]) <= demand_limit[p]
    model.demand_con = pyo.Constraint(range(23), rule=demand_rule)
    def cap_rule(mdl, r):
        return sum(mdl.x[p, r] for p in compatible[r]) <= route_capacity[r]
    model.cap_con = pyo.Constraint(range(15), rule=cap_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'solve failed'}