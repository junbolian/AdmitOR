import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1, 2]
    periods = [0, 1, 2, 3, 4, 5]

    profit = params["profit_per_unit"]
    holding = params["holding_cost_per_unit"]
    grinder_h = params["grinder_hours_per_unit"]
    drill_h = params["drill_hours_per_unit"]
    borer_h = params["borer_hours_per_unit"]
    grinder_cap = params["grinder_capacity_per_period"]
    drill_cap = params["drill_capacity_per_period"]
    borer_cap = params["borer_capacity_per_period"]
    max_inv = params["max_inventory_per_product"]
    max_sales = [
        params["max_sales_product_0"],
        params["max_sales_product_1"],
        params["max_sales_product_2"],
    ]
    terminal = params["terminal_inventory_target"]

    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            profit[p] * mdl.sales[p, t] - holding * mdl.inv[p, t]
            for p in products
            for t in periods
        )

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance_rule(mdl, p, t):
        if t == 0:
            return mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]

    model.balance = pyo.Constraint(products, periods, rule=balance_rule)

    def terminal_rule(mdl, p):
        return mdl.inv[p, 5] == terminal

    model.terminal_inv = pyo.Constraint(products, rule=terminal_rule)

    def grinder_rule(mdl, t):
        return sum(grinder_h[p] * mdl.prod[p, t] for p in products) <= grinder_cap

    model.grinder_cap = pyo.Constraint(periods, rule=grinder_rule)

    def drill_rule(mdl, t):
        cap = 0 if t == 2 else drill_cap
        return sum(drill_h[p] * mdl.prod[p, t] for p in products) <= cap

    model.drill_cap = pyo.Constraint(periods, rule=drill_rule)

    def borer_rule(mdl, t):
        return sum(borer_h[p] * mdl.prod[p, t] for p in products) <= borer_cap

    model.borer_cap = pyo.Constraint(periods, rule=borer_rule)

    def inv_limit_rule(mdl, p, t):
        return mdl.inv[p, t] <= max_inv

    model.inv_limit = pyo.Constraint(products, periods, rule=inv_limit_rule)

    def sales_limit_rule(mdl, p, t):
        return mdl.sales[p, t] <= max_sales[p][t]

    model.sales_limit = pyo.Constraint(products, periods, rule=sales_limit_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}