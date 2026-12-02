import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenue = params["revenue"]
    demand = params["demand"]
    capacity = params["capacity"]

    usage = [
        [2, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 24],
        [0, 1, 2, 4, 6, 7, 8, 9, 10, 11, 12, 14, 16, 17, 19, 20, 21, 22, 23, 24],
        [0, 1, 5, 6, 8, 9, 13, 14, 15, 16, 17, 19, 23],
        [0, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 15, 17, 18, 19, 20, 21, 22, 23, 24],
        [1, 2, 3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 19, 20, 22, 23],
        [1, 2, 6, 9, 10, 12, 14, 15, 16, 17, 18, 19, 21, 22, 23],
        [0, 1, 2, 3, 4, 5, 7, 9, 10, 11, 12, 14, 15, 16, 17, 19, 20, 22, 23],
        [0, 1, 2, 5, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 24],
        [1, 2, 4, 5, 6, 8, 10, 12, 13, 14, 16, 17, 18, 19, 20, 22, 23],
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 18, 20, 21, 22],
        [0, 1, 2, 3, 4, 5, 7, 8, 9, 11, 14, 17, 18, 20, 21, 22, 23, 24],
        [0, 4, 6, 7, 9, 10, 13, 14, 15, 18, 19, 20, 21, 22, 24],
        [1, 2, 3, 4, 6, 7, 8, 9, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24],
        [0, 1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 24],
        [0, 1, 2, 3, 4, 5, 6, 9, 10, 13, 14, 15, 17, 18, 21, 23],
    ]

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, 24)
    model.R = pyo.RangeSet(0, 14)

    model.x = pyo.Var(model.P, domain=pyo.NonNegativeReals, bounds=lambda m, i: (0, demand[i]))

    def resource_rule(m, r):
        return sum(m.x[i] for i in usage[r]) <= capacity[r]

    model.resource_con = pyo.Constraint(model.R, rule=resource_rule)

    model.obj = pyo.Objective(expr=sum(revenue[i] * model.x[i] for i in model.P), sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}