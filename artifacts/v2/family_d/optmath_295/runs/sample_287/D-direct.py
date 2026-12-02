import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    availability = params["availability"]
    demand = params["demand"]
    capacity = params["capacity"]
    cost = params["cost"]

    n_types = len(availability)
    n_routes = len(demand)

    model = pyo.ConcreteModel()
    model.types = pyo.RangeSet(0, n_types - 1)
    model.routes = pyo.RangeSet(0, n_routes - 1)

    model.x = pyo.Var(model.types, model.routes, domain=pyo.NonNegativeIntegers)

    def obj_rule(m):
        return sum(cost[i][j] * m.x[i, j] for i in m.types for j in m.routes)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def avail_rule(m, i):
        return sum(m.x[i, j] for j in m.routes) <= availability[i]

    model.avail_con = pyo.Constraint(model.types, rule=avail_rule)

    def demand_rule(m, j):
        return sum(capacity[i][j] * m.x[i, j] for i in m.types) >= demand[j]

    model.demand_con = pyo.Constraint(model.routes, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}