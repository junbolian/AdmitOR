import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_ordering_cost = params["fixed_ordering_cost"]
    variable_ordering_cost = params["variable_ordering_cost"]
    inventory_holding_cost = params["inventory_holding_cost"]
    demand = params["demand"]
    max_order_quantity = params["max_order_quantity"]
    initial_inventory = params["initial_inventory"]
    final_inventory = params["final_inventory"]

    n_periods = 14
    T = range(n_periods)

    model = pyo.ConcreteModel()
    model.y = pyo.Var(T, domain=pyo.Binary)
    model.x = pyo.Var(T, domain=pyo.NonNegativeReals)
    model.I = pyo.Var(T, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(
            fixed_ordering_cost[t] * mod.y[t]
            + variable_ordering_cost[t] * mod.x[t]
            + inventory_holding_cost[t] * mod.I[t]
            for t in T
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(mod, t):
        prev_inv = initial_inventory if t == 0 else mod.I[t - 1]
        return prev_inv + mod.x[t] == demand[t] + mod.I[t]

    model.balance = pyo.Constraint(T, rule=balance_rule)

    def final_rule(mod):
        return mod.I[n_periods - 1] == final_inventory

    model.final_inv_con = pyo.Constraint(rule=final_rule)

    def limit_rule(mod, t):
        return mod.x[t] <= max_order_quantity * mod.y[t]

    model.order_limit = pyo.Constraint(T, rule=limit_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}