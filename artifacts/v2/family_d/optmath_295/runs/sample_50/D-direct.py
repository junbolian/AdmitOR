import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    availability = params["availability"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]
    n_types = len(availability)
    n_routes = len(demand)
    model = pyo.ConcreteModel()
    model.types = pyo.RangeSet(0, n_types - 1)
    model.routes = pyo.RangeSet(0, n_routes - 1)
    model.x = pyo.Var(model.types, model.routes, domain=pyo.NonNegativeIntegers)

    def objective_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for i in mod.types for j in mod.routes)
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def availability_rule(mod, i):
        return sum(mod.x[i, j] for j in mod.routes) <= availability[i]
    model.availability_constraint = pyo.Constraint(model.types, rule=availability_rule)

    def demand_rule(mod, j):
        return sum(capacity[i][j] * mod.x[i, j] for i in mod.types) >= demand[j]
    model.demand_constraint = pyo.Constraint(model.routes, rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}