import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    availability = params["availability"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    n_aircraft = len(availability)
    n_routes = len(demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_aircraft - 1)
    model.J = pyo.RangeSet(0, n_routes - 1)
    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeIntegers)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def avail_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= availability[i]
    model.avail_con = pyo.Constraint(model.I, rule=avail_rule)

    def dem_rule(mdl, j):
        return sum(capacity[i][j] * mdl.x[i, j] for i in mdl.I) >= demand[j]
    model.dem_con = pyo.Constraint(model.J, rule=dem_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}