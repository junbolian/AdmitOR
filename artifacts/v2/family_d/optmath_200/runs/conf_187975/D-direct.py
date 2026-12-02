import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    facilities = range(7)
    centers = range(6)
    supply = [params[f"supply_{i}"] for i in facilities]
    demand = [params[f"demand_{j}"] for j in centers]
    cost = [params[f"cost_{i}"] for i in facilities]
    cap = [params[f"cap_{i}"] for i in facilities]
    model.x = pyo.Var(facilities, centers, domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in facilities for j in centers),
        sense=pyo.minimize,
    )
    model.supply_con = pyo.Constraint(
        facilities,
        rule=lambda mdl, i: sum(mdl.x[i, j] for j in centers) <= supply[i],
    )
    model.demand_con = pyo.Constraint(
        centers,
        rule=lambda mdl, j: sum(mdl.x[i, j] for i in facilities) == demand[j],
    )
    model.cap_con = pyo.Constraint(
        facilities,
        centers,
        rule=lambda mdl, i, j: mdl.x[i, j] <= cap[i][j],
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}