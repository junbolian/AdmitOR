import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = range(3)
    periods = range(5)

    profit = params["profit_per_unit"]
    hold_cost = params["holding_cost_per_unit_per_period"]
    g_hours = params["grinder_hours_per_unit"]
    d_hours = params["drill_hours_per_unit"]
    b_hours = params["borer_hours_per_unit"]
    g_cap = params["grinder_capacity_per_period"]
    d_cap = params["drill_capacity_per_period"]
    b_cap = params["borer_capacity_per_period"]
    max_inv = params["max_inventory_per_product"]
    sales_lim = [
        params["sales_limits_product0"],
        params["sales_limits_product1"],
        params["sales_limits_product2"],
    ]
    target_end = params["target_inventory_end_period4"]

    model.production = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return (
            sum(profit[p] * mdl.sales[p, t] for p in products for t in periods)
            - sum(hold_cost * mdl.inventory[p, t] for p in products for t in periods)
        )

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance0_rule(mdl, p):
        return mdl.production[p, 0] == mdl.sales[p, 0] + mdl.inventory[p, 0]

    model.balance0 = pyo.Constraint(products, rule=balance0_rule)

    def balance_rule(mdl, p, t):
        return mdl.inventory[p, t - 1] + mdl.production[p, t] == mdl.sales[p, t] + mdl.inventory[p, t]

    model.balance = pyo.Constraint(products, range(1, 5), rule=balance_rule)

    def grinder_rule(mdl, t):
        return sum(g_hours[p] * mdl.production[p, t] for p in products) <= g_cap[t]

    model.grinder_cap = pyo.Constraint(periods, rule=grinder_rule)

    def drill_rule(mdl, t):
        return sum(d_hours[p] * mdl.production[p, t] for p in products) <= d_cap[t]

    model.drill_cap = pyo.Constraint(periods, rule=drill_rule)

    def borer_rule(mdl, t):
        return sum(b_hours[p] * mdl.production[p, t] for p in products) <= b_cap[t]

    model.borer_cap = pyo.Constraint(periods, rule=borer_rule)

    def inv_limit_rule(mdl, p, t):
        return mdl.inventory[p, t] <= max_inv

    model.inv_limit = pyo.Constraint(products, periods, rule=inv_limit_rule)

    def sales_limit_rule(mdl, p, t):
        return mdl.sales[p, t] <= sales_lim[p][t]

    model.sales_limit = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def target_rule(mdl, p):
        return mdl.inventory[p, 4] == target_end

    model.target_inv = pyo.Constraint(products, rule=target_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible or failed"}