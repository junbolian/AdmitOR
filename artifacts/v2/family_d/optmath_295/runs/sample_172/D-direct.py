import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit_per_unit"]
    hold_cost = params["holding_cost_per_unit_per_period"]
    capacity = params["machine_capacity_hours"]
    proc_time = params["processing_time_hours"]
    max_inv = params["max_inventory_per_product"]
    max_sales = params["max_sales_per_product_per_period"]
    target_inv = params["target_final_inventory"]

    products = range(3)
    periods = range(5)
    machines = range(3)

    model = pyo.ConcreteModel()

    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        sales_profit = sum(profit[p] * mod.sales[p, t] for p in products for t in periods)
        holding = hold_cost * sum(mod.inv[p, t] for p in products for t in periods)
        return sales_profit - holding

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance0_rule(mod, p):
        return mod.prod[p, 0] == mod.sales[p, 0] + mod.inv[p, 0]

    model.balance0 = pyo.Constraint(products, rule=balance0_rule)

    def balance_rule(mod, p, t):
        return mod.inv[p, t - 1] + mod.prod[p, t] == mod.sales[p, t] + mod.inv[p, t]

    model.balance = pyo.Constraint(products, range(1, 5), rule=balance_rule)

    def capacity_rule(mod, mach, t):
        return sum(proc_time[mach][p] * mod.prod[p, t] for p in products) <= capacity[mach][t]

    model.machine_cap = pyo.Constraint(machines, periods, rule=capacity_rule)

    def inv_limit_rule(mod, p, t):
        return mod.inv[p, t] <= max_inv

    model.inv_limit = pyo.Constraint(products, periods, rule=inv_limit_rule)

    def sales_limit_rule(mod, p, t):
        return mod.sales[p, t] <= max_sales[p][t]

    model.sales_limit = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def target_rule(mod, p):
        return mod.inv[p, 4] == target_inv[p]

    model.final_inv = pyo.Constraint(products, rule=target_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}