import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    opening_cost = params["opening_cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    transport_cost = params["transport_cost"]

    I = range(len(demand))
    J = range(len(opening_cost))

    model = pyo.ConcreteModel()

    model.y = pyo.Var(J, domain=pyo.Binary)
    model.x = pyo.Var(I, J, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=(
            sum(opening_cost[j] * model.y[j] for j in J)
            + sum(transport_cost[i][j] * demand[i] * model.x[i, j] for i in I for j in J)
        ),
        sense=pyo.minimize,
    )

    model.assign = pyo.ConstraintList()
    for i in I:
        model.assign.add(sum(model.x[i, j] for j in J) == 1)

    model.cap = pyo.ConstraintList()
    for j in J:
        model.cap.add(
            sum(demand[i] * model.x[i, j] for i in I) <= capacity[j] * model.y[j]
        )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}