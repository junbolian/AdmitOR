import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]
    origins = range(4)
    dests = range(4)
    model = pyo.ConcreteModel()
    model.flow = pyo.Var(origins, dests, domain=pyo.NonNegativeReals)
    model.cap_con = pyo.Constraint(
        origins, dests,
        rule=lambda mod, i, j: mod.flow[i, j] <= capacity[i][j]
    )
    model.supply_con = pyo.Constraint(
        origins,
        rule=lambda mod, i: sum(mod.flow[i, j] for j in dests) == supply[i]
    )
    model.demand_con = pyo.Constraint(
        dests,
        rule=lambda mod, j: sum(mod.flow[i, j] for i in origins) == demand[j]
    )
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.flow[i, j] for i in origins for j in dests),
        sense=pyo.minimize
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}