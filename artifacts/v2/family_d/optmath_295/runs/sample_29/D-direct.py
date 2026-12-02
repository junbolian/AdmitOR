import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    shipping_cost = params["shipping_cost"]
    demand = params["demand"]
    capacity = params["capacity"]

    F = range(5)
    C = range(7)

    model = pyo.ConcreteModel()

    model.y = pyo.Var(F, domain=pyo.Binary)
    model.x = pyo.Var(F, C, domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=(
            sum(fixed_cost[i] * model.y[i] for i in F)
            + sum(shipping_cost[i][j] * model.x[i, j] for i in F for j in C)
        ),
        sense=pyo.minimize,
    )

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in F) == demand[j]

    model.demand_con = pyo.Constraint(C, rule=demand_rule)

    def cap_rule(mod, i):
        return sum(mod.x[i, j] for j in C) <= capacity[i] * mod.y[i]

    model.cap_con = pyo.Constraint(F, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}