import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]
    I = range(len(supply))
    J = range(len(demand))
    model = pyo.ConcreteModel()
    model.x = pyo.Var(I, J, within=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in I for j in J),
        sense=pyo.minimize,
    )
    model.supply_con = pyo.Constraint(
        I, rule=lambda m, i: sum(m.x[i, j] for j in J) == supply[i]
    )
    model.demand_con = pyo.Constraint(
        J, rule=lambda m, j: sum(m.x[i, j] for i in I) == demand[j]
    )
    model.cap_con = pyo.Constraint(
        I, J, rule=lambda m, i, j: m.x[i, j] <= capacity[i][j]
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}