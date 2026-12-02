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

    def demand_rule(mod, i):
        return mod.x[i] <= demand[i]
    model.demand_con = pyo.Constraint(packages, rule=demand_rule)

    leg_packages = [
        [2, 3, 4, 5, 7, 9],
        [0, 2, 3, 4, 9, 10],
        [7, 8, 10],
        [2, 3, 5],
        [1, 2, 4, 8, 9],
        [3, 5, 6, 7, 8, 9],
        [0, 1, 3, 4, 5, 9],
    ]

    def capacity_rule(mod, j):
        return sum(mod.x[i] for i in leg_packages[j]) <= capacity[j]
    model.capacity_con = pyo.Constraint(legs, rule=capacity_rule)

    def obj_rule(mod):
        return sum(revenue[i] * mod.x[i] for i in packages)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'failed'}