import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenue = params["revenue"]
    demand_limit = params["demand_limit"]
    capacity_limit = params["capacity_limit"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 23)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeIntegers)

    def demand_con(mdl, i):
        return mdl.x[i] <= demand_limit[i]
    model.demand_con = pyo.Constraint(model.I, rule=demand_con)

    package_groups = [
        [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 21, 22, 23],
        [0, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 15, 17, 18, 19, 20, 21, 22],
        [0, 1, 2, 3, 4, 5, 6, 8, 9, 11, 13, 14, 15, 17, 18, 19, 20, 22, 23],
        [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 23],
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23],
        [0, 1, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 22, 23],
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23],
        [0, 2, 5, 6, 7, 8, 9, 11, 12, 13, 15, 17, 20, 21, 23],
        [1, 2, 3, 5, 7, 8, 9, 11, 12, 13, 14, 15, 17, 19, 20, 21, 23],
        [2, 3, 4, 5, 6, 9, 11, 12, 14, 15, 16, 18, 19, 20, 21, 23],
        [0, 2, 3, 4, 5, 6, 7, 9, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22],
        [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23],
        [0, 1, 3, 4, 6, 7, 8, 9, 10, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23],
        [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 17, 18, 19, 20, 21, 22, 23],
        [0, 1, 8, 9, 10, 11, 13, 15, 16, 17, 18, 19, 20, 22, 23],
    ]

    def capacity_con(mdl, j):
        return sum(mdl.x[i] for i in package_groups[j]) <= capacity_limit[j]
    model.capacity_con = pyo.Constraint(range(15), rule=capacity_con)

    def total_rev(mdl):
        return sum(revenue[i] * mdl.x[i] for i in mdl.I)
    model.total_rev = pyo.Objective(rule=total_rev, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_rev))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}