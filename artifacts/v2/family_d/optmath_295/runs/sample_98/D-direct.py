import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1, 2]
    months = [0, 1, 2, 3, 4, 5]

    demand = params["demand"]
    production_cost = params["production_cost"]
    setup_cost = params["setup_cost"]
    holding_cost = params["holding_cost"]
    capacity = params["capacity"]
    capacity_consumption = params["capacity_consumption"]

    model.production = pyo.Var(products, months, domain=pyo.NonNegativeReals)
    model.setup_flag = pyo.Var(products, months, domain=pyo.Binary)
    model.inventory = pyo.Var(products, months, domain=pyo.NonNegativeReals)

    def objective_rule(mod):
        return sum(
            production_cost[p][t] * mod.production[p, t]
            + setup_cost[p][t] * mod.setup_flag[p, t]
            + holding_cost[p] * mod.inventory[p, t]
            for p in products
            for t in months
        )

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def balance_rule(mod, p, t):
        if t == 0:
            return mod.inventory[p, t] == mod.production[p, t] - demand[p][t]
        return mod.inventory[p, t] == mod.inventory[p, t - 1] + mod.production[p, t] - demand[p][t]

    model.balance = pyo.Constraint(products, months, rule=balance_rule)

    def setup_link_rule(mod, p, t):
        remaining_demand = sum(demand[p][k] for k in range(t, 6))
        return mod.production[p, t] <= remaining_demand * mod.setup_flag[p, t]

    model.setup_link = pyo.Constraint(products, months, rule=setup_link_rule)

    def capacity_rule(mod, t):
        return sum(capacity_consumption[p] * mod.production[p, t] for p in products) <= capacity[t]

    model.resource_capacity = pyo.Constraint(months, rule=capacity_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}