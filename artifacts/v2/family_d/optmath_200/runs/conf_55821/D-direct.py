import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit_per_unit"]
    hold_cost = params["holding_cost_per_unit_period"]
    grind_cap = params["grinder_capacity"]
    drill_cap = params["drill_capacity"]
    borer_cap = params["borer_capacity"]
    max_inv = params["max_inventory"]
    target_inv = params["target_inventory_period4"]
    sales_lim = [
        params["sales_limit_product0"],
        params["sales_limit_product1"],
        params["sales_limit_product2"],
        params["sales_limit_product3"],
    ]

    products = range(4)
    periods = range(5)
    grinder_time = [1, 1, 2, 2]
    drill_time = [2, 2, 2, 2]
    borer_time = [1, 1, 1, 1]

    model = pyo.ConcreteModel()
    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        revenue = sum(profit[p] * mdl.sales[p, t] for p in products for t in periods)
        holding = hold_cost * sum(mdl.inv[p, t] for p in products for t in periods)
        return revenue - holding

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance_rule(mdl, p, t):
        if t == 0:
            return mdl.prod[p, 0] == mdl.sales[p, 0] + mdl.inv[p, 0]
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]

    model.balance = pyo.Constraint(products, periods, rule=balance_rule)

    def grind_rule(mdl, t):
        return sum(grinder_time[p] * mdl.prod[p, t] for p in products) <= grind_cap[t]

    model.grind_cap_con = pyo.Constraint(periods, rule=grind_rule)

    def drill_rule(mdl, t):
        return sum(drill_time[p] * mdl.prod[p, t] for p in products) <= drill_cap[t]

    model.drill_cap_con = pyo.Constraint(periods, rule=drill_rule)

    def borer_rule(mdl, t):
        return sum(borer_time[p] * mdl.prod[p, t] for p in products) <= borer_cap[t]

    model.borer_cap_con = pyo.Constraint(periods, rule=borer_rule)

    def inv_limit_rule(mdl, p, t):
        return mdl.inv[p, t] <= max_inv

    model.inv_limit = pyo.Constraint(products, periods, rule=inv_limit_rule)

    def sales_limit_rule(mdl, p, t):
        return mdl.sales[p, t] <= sales_lim[p][t]

    model.sales_limit = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def target_rule(mdl, p):
        return mdl.inv[p, 4] == target_inv

    model.target_inv = pyo.Constraint(products, rule=target_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}