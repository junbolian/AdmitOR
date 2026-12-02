import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    warehouses = range(6)
    stores = range(6)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(warehouses, stores, domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in warehouses for j in stores),
        sense=pyo.minimize,
    )
    model.supply_con = pyo.Constraint(
        warehouses,
        rule=lambda mdl, i: sum(mdl.x[i, j] for j in stores) == supply[i],
    )
    model.demand_con = pyo.Constraint(
        stores,
        rule=lambda mdl, j: sum(mdl.x[i, j] for i in warehouses) == demand[j],
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}