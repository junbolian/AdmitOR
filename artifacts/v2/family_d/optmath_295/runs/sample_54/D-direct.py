import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    n_fac = len(supply)
    n_cen = len(demand)
    model = pyo.ConcreteModel()
    model.facilities = pyo.RangeSet(0, n_fac - 1)
    model.centers = pyo.RangeSet(0, n_cen - 1)
    model.ship = pyo.Var(model.facilities, model.centers, domain=pyo.NonNegativeReals)
    model.supply_con = pyo.ConstraintList()
    for i in range(n_fac):
        model.supply_con.add(sum(model.ship[i, j] for j in range(n_cen)) == supply[i])
    model.demand_con = pyo.ConstraintList()
    for j in range(n_cen):
        model.demand_con.add(sum(model.ship[i, j] for i in range(n_fac)) == demand[j])
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.ship[i, j] for i in range(n_fac) for j in range(n_cen)),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}