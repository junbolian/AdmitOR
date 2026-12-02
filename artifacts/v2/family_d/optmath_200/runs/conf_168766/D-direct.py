import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_ordering_cost = params["fixed_ordering_cost"]
    unit_purchase_cost = params["unit_purchase_cost"]
    holding_cost = params["holding_cost"]
    demand = params["demand"]
    order_limit = params["order_limit"]

    T = range(len(demand))

    model = pyo.ConcreteModel()

    model.y = pyo.Var(T, domain=pyo.Binary)
    model.x = pyo.Var(T, domain=pyo.NonNegativeReals)
    model.I = pyo.Var(T, domain=pyo.NonNegativeReals)

    def balance_rule(m, t):
        prev = 0.0 if t == 0 else m.I[t - 1]
        return prev + m.x[t] == demand[t] + m.I[t]
    model.balance = pyo.Constraint(T, rule=balance_rule)

    def end_inv_rule(m):
        return m.I[T[-1]] == 0.0
    model.end_inv = pyo.Constraint(rule=end_inv_rule)

    def order_limit_rule(m, t):
        return m.x[t] <= order_limit * m.y[t]
    model.order_cap = pyo.Constraint(T, rule=order_limit_rule)

    def obj_rule(m):
        return sum(
            fixed_ordering_cost[t] * m.y[t]
            + unit_purchase_cost[t] * m.x[t]
            + holding_cost[t] * m.I[t]
            for t in T
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    obj_val = float(pyo.value(model.obj))
    return {"objective": obj_val, "status": "optimal"}