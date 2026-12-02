import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    aircraft = range(7)
    routes = range(7)
    availability = params["aircraft_availability"]
    demand = params["route_demand"]
    capability = params["capability"]
    op_cost = params["operational_cost"]

    model.x = pyo.Var(aircraft, routes, domain=pyo.NonNegativeIntegers)

    model.objective = pyo.Objective(
        expr=sum(op_cost[a][r] * model.x[a, r] for a in aircraft for r in routes),
        sense=pyo.minimize,
    )

    model.availability_constraints = pyo.ConstraintList()
    for a in aircraft:
        model.availability_constraints.add(
            sum(model.x[a, r] for r in routes) <= availability[a]
        )

    model.demand_constraints = pyo.ConstraintList()
    for r in routes:
        model.demand_constraints.add(
            sum(capability[a][r] * model.x[a, r] for a in aircraft) >= demand[r]
        )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}