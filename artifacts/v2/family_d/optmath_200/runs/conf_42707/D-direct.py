import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    shipping_cost = params["shipping_cost"]

    model = pyo.ConcreteModel()
    facilities = range(4)
    customers = range(8)

    model.y = pyo.Var(facilities, domain=pyo.Binary)
    model.x = pyo.Var(facilities, customers, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return (
            sum(fixed_cost[i] * mdl.y[i] for i in facilities)
            + sum(shipping_cost[i][j] * mdl.x[i, j] for i in facilities for j in customers)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in facilities) == demand[j]

    model.demand_con = pyo.Constraint(customers, rule=demand_rule)

    def capacity_rule(mdl, i):
        return sum(mdl.x[i, j] for j in customers) <= capacity[i] * mdl.y[i]

    model.capacity_con = pyo.Constraint(facilities, rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}