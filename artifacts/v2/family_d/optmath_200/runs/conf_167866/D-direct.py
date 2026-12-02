import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    model = pyo.ConcreteModel()
    origins = range(len(supply))
    dests = range(len(demand))

    model.x = pyo.Var(origins, dests, domain=pyo.NonNegativeReals)

    model.supply_con = pyo.ConstraintList()
    for i in origins:
        model.supply_con.add(sum(model.x[i, j] for j in dests) == supply[i])

    model.demand_con = pyo.ConstraintList()
    for j in dests:
        model.demand_con.add(sum(model.x[i, j] for i in origins) == demand[j])

    model.cap_con = pyo.ConstraintList()
    for i in origins:
        for j in dests:
            model.cap_con.add(model.x[i, j] <= capacity[i][j])

    model.objective = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in origins for j in dests),
        sense=pyo.minimize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}