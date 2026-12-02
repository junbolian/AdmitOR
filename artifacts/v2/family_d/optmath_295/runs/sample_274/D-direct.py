import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenues = params["revenues"]
    demand_limits = params["demand_limits"]
    leg_capacities = params["leg_capacities"]

    model = pyo.ConcreteModel()
    packages = range(11)
    legs = range(5)

    model.x = pyo.Var(packages, domain=pyo.NonNegativeIntegers)

    def demand_rule(mdl, i):
        return mdl.x[i] <= demand_limits[i]
    model.demand_con = pyo.Constraint(packages, rule=demand_rule)

    leg_usage = [
        [1, 2, 4, 5, 6, 7],
        [0, 2, 4, 6, 8, 9, 10],
        [2, 3, 4, 10],
        [1, 6, 7, 10],
        [1, 3, 6, 7, 8, 9],
    ]

    def capacity_rule(mdl, j):
        return sum(mdl.x[i] for i in leg_usage[j]) <= leg_capacities[j]
    model.capacity_con = pyo.Constraint(legs, rule=capacity_rule)

    def obj_rule(mdl):
        return sum(revenues[i] * mdl.x[i] for i in packages)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}