import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = range(4)
    periods = range(6)

    profit_per_unit = params["profit_per_unit"]
    holding_cost = params["holding_cost"]
    grinding_capacity = params["grinding_capacity"]
    grinding_hours_per_unit = params["grinding_hours_per_unit"]
    drilling_capacity = params["drilling_capacity"]
    drilling_hours_per_unit = params["drilling_hours_per_unit"]
    boring_capacity = params["boring_capacity"]
    boring_hours_per_unit = params["boring_hours_per_unit"]
    max_inventory = params["max_inventory"]
    sales_limit = params["sales_limit"]
    final_inventory = params["final_inventory"]

    model.production = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def objective_rule(m):
        sales_profit = sum(profit_per_unit[p] * m.sales[p, t] for p in products for t in periods)
        total_holding = holding_cost * sum(m.inventory[p, t] for p in products for t in periods)
        return sales_profit - total_holding

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def initial_balance_rule(m, p):
        return m.production[p, 0] == m.sales[p, 0] + m.inventory[p, 0]

    model.initial_balance = pyo.Constraint(products, rule=initial_balance_rule)

    def balance_rule(m, p, t):
        return m.inventory[p, t - 1] + m.production[p, t] == m.sales[p, t] + m.inventory[p, t]

    model.balance = pyo.Constraint(products, range(1, 6), rule=balance_rule)

    def final_inventory_rule(m, p):
        return m.inventory[p, 5] == final_inventory[p]

    model.final_inventory_con = pyo.Constraint(products, rule=final_inventory_rule)

    def inventory_limit_rule(m, p, t):
        return m.inventory[p, t] <= max_inventory

    model.inventory_limit = pyo.Constraint(products, periods, rule=inventory_limit_rule)

    def sales_limit_rule(m, p, t):
        return m.sales[p, t] <= sales_limit[p][t]

    model.sales_limit_con = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def grinding_rule(m, t):
        return sum(grinding_hours_per_unit[p] * m.production[p, t] for p in products) <= grinding_capacity[t]

    model.grinding = pyo.Constraint(periods, rule=grinding_rule)

    def drilling_rule(m, t):
        return sum(drilling_hours_per_unit[p] * m.production[p, t] for p in products) <= drilling_capacity[t]

    model.drilling = pyo.Constraint(periods, rule=drilling_rule)

    def boring_rule(m, t):
        return sum(boring_hours_per_unit[p] * m.production[p, t] for p in products) <= boring_capacity[t]

    model.boring = pyo.Constraint(periods, rule=boring_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}