import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    demand = params["demand"]
    shipping_cost = [
        params["shipping_cost_f0"],
        params["shipping_cost_f1"],
        params["shipping_cost_f2"],
        params["shipping_cost_f3"],
    ]
    capacity = params["capacity"]

    facilities = range(4)
    customers = range(8)

    model = pyo.ConcreteModel()
    model.y = pyo.Var(facilities, domain=pyo.Binary)
    model.x = pyo.Var(facilities, customers, domain=pyo.NonNegativeReals)

    def demand_rule(mdl, c):
        return sum(mdl.x[f, c] for f in facilities) == demand[c]
    model.demand_con = pyo.Constraint(customers, rule=demand_rule)

    def capacity_rule(mdl, f):
        return sum(mdl.x[f, c] for c in customers) <= capacity[f] * mdl.y[f]
    model.capacity_con = pyo.Constraint(facilities, rule=capacity_rule)

    def obj_rule(mdl):
        fixed = sum(fixed_cost[f] * mdl.y[f] for f in facilities)
        ship = sum(shipping_cost[f][c] * mdl.x[f, c] for f in facilities for c in customers)
        return fixed + ship
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}