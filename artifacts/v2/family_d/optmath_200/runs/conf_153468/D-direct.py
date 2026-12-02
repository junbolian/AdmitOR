import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    revenue = params["revenue"]
    holding_cost = params["holding_cost"]
    grinder_capacity = params["grinder_capacity"]
    drill_capacity = params["drill_capacity"]
    borer_capacity = params["borer_capacity"]
    grinder_time = params["grinder_time"]
    drill_time = params["drill_time"]
    borer_time = params["borer_time"]
    max_inventory = params["max_inventory"]
    sales_limits = params["sales_limits"]
    target_inventory = params["target_inventory"]

    products = [0, 1, 2]
    periods = [0, 1, 2, 3]

    model = pyo.ConcreteModel()

    model.produce = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        total_revenue = sum(revenue[p] * mod.sales[p, t] for p in products for t in periods)
        total_holding = sum(holding_cost * mod.inventory[p, t] for p in products for t in periods)
        return total_revenue - total_holding

    model.profit = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def initial_balance_rule(mod, p):
        return mod.produce[p, 0] == mod.sales[p, 0] + mod.inventory[p, 0]

    model.initial_balance = pyo.Constraint(products, rule=initial_balance_rule)

    def inventory_flow_rule(mod, p, t):
        return mod.inventory[p, t - 1] + mod.produce[p, t] == mod.sales[p, t] + mod.inventory[p, t]

    model.inventory_flow = pyo.Constraint(products, [1, 2, 3], rule=inventory_flow_rule)

    def grinder_capacity_rule(mod, t):
        return sum(grinder_time[p] * mod.produce[p, t] for p in products) <= grinder_capacity

    model.grinder_cap = pyo.Constraint(periods, rule=grinder_capacity_rule)

    def drill_capacity_rule(mod, t):
        return sum(drill_time[p] * mod.produce[p, t] for p in products) <= drill_capacity

    model.drill_cap = pyo.Constraint(periods, rule=drill_capacity_rule)

    def borer_capacity_rule(mod, t):
        return sum(borer_time[p] * mod.produce[p, t] for p in products) <= borer_capacity

    model.borer_cap = pyo.Constraint(periods, rule=borer_capacity_rule)

    def max_inventory_rule(mod, p, t):
        return mod.inventory[p, t] <= max_inventory

    model.max_inv = pyo.Constraint(products, periods, rule=max_inventory_rule)

    def sales_limit_rule(mod, p, t):
        return mod.sales[p, t] <= sales_limits[t][p]

    model.sales_limit = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def target_inventory_rule(mod, p):
        return mod.inventory[p, 3] == target_inventory[p]

    model.target_inv = pyo.Constraint(products, rule=target_inventory_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.profit))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}