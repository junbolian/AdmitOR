import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    products = [0, 1]
    periods = [0, 1, 2, 3]

    profit = {
        0: params["profit_per_unit_product0"],
        1: params["profit_per_unit_product1"],
    }
    hold_cost = params["holding_cost_per_unit_per_period"]
    grind_cap = params["grinder_capacity_per_period"]
    drill_cap = params["drill_capacity_per_period"]
    borer_cap = params["borer_capacity_per_period"]
    grind_hrs = {
        0: params["grinder_hours_product0"],
        1: params["grinder_hours_product1"],
    }
    drill_hrs = {
        0: params["drill_hours_product0"],
        1: params["drill_hours_product1"],
    }
    borer_hrs = {
        0: params["borer_hours_product0"],
        1: params["borer_hours_product1"],
    }
    max_inv = params["max_inventory_per_product_per_period"]
    max_sales = {
        0: params["max_sales_product0_per_period"],
        1: params["max_sales_product1_per_period"],
    }
    term_inv = {
        0: params["terminal_inventory_product0"],
        1: params["terminal_inventory_product1"],
    }

    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        revenue = sum(profit[p] * mdl.sales[p, t] for p in products for t in periods)
        holding = hold_cost * sum(mdl.inv[p, t] for p in products for t in periods)
        return revenue - holding

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance_init_rule(mdl, p):
        return mdl.prod[p, 0] == mdl.sales[p, 0] + mdl.inv[p, 0]

    model.balance_init = pyo.Constraint(products, rule=balance_init_rule)

    def balance_rule(mdl, p, t):
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]

    model.balance = pyo.Constraint(products, [1, 2, 3], rule=balance_rule)

    def terminal_rule(mdl, p):
        return mdl.inv[p, 3] == term_inv[p]

    model.terminal_inv = pyo.Constraint(products, rule=terminal_rule)

    def grind_rule(mdl, t):
        return sum(grind_hrs[p] * mdl.prod[p, t] for p in products) <= grind_cap[t]

    model.grind_limit = pyo.Constraint(periods, rule=grind_rule)

    def drill_rule(mdl, t):
        return sum(drill_hrs[p] * mdl.prod[p, t] for p in products) <= drill_cap[t]

    model.drill_limit = pyo.Constraint(periods, rule=drill_rule)

    def borer_rule(mdl, t):
        return sum(borer_hrs[p] * mdl.prod[p, t] for p in products) <= borer_cap[t]

    model.borer_limit = pyo.Constraint(periods, rule=borer_rule)

    def inv_max_rule(mdl, p, t):
        return mdl.inv[p, t] <= max_inv

    model.inv_limit = pyo.Constraint(products, periods, rule=inv_max_rule)

    def sales_max_rule(mdl, p, t):
        return mdl.sales[p, t] <= max_sales[p][t]

    model.sales_limit = pyo.Constraint(products, periods, rule=sales_max_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}