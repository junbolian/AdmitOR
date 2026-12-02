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
    model.x = pyo.Var(range(n_aircraft), range(n_routes), domain=pyo.NonNegativeIntegers)
    model.avail_limits = pyo.ConstraintList()
    for a in range(n_aircraft):
        model.avail_limits.add(sum(model.x[a, r] for r in range(n_routes)) <= availability[a])
    model.route_demands = pyo.ConstraintList()
    for r in range(n_routes):
        model.route_demands.add(sum(capacity[a][r] * model.x[a, r] for a in range(n_aircraft)) >= demand[r])
    model.obj = pyo.Objective(
        expr=sum(cost[a][r] * model.x[a, r] for a in range(n_aircraft) for r in range(n_routes)),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}