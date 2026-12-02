import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]
    origins = range(len(supply))
    destinations = range(len(demand))
    model = pyo.ConcreteModel()
    model.x = pyo.Var(origins, destinations, domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in origins for j in destinations),
        sense=pyo.minimize,
    )
    model.supply_con = pyo.Constraint(
        origins,
        rule=lambda m, i: sum(m.x[i, j] for j in destinations) == supply[i],
    )
    model.demand_con = pyo.Constraint(
        destinations,
        rule=lambda m, j: sum(m.x[i, j] for i in origins) == demand[j],
    )
    model.cap_con = pyo.Constraint(
        origins,
        destinations,
        rule=lambda m, i, j: m.x[i, j] <= capacity[i][j],
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}