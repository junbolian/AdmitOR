import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1, 2]
    periods = [0, 1, 2, 3, 4]

    profit = params["profit_per_unit"]
    hold_cost = params["holding_cost_per_unit"]
    grind_cap = params["grinder_capacity"]
    drill_cap = params["drill_capacity"]
    bore_cap = params["borer_capacity"]
    hours = [
        params["machine_hours_product0"],
        params["machine_hours_product1"],
        params["machine_hours_product2"],
    ]
    max_inv = params["max_inventory_per_product"]
    sales_lim = [
        params["sales_limit_product0"],
        params["sales_limit_product1"],
        params["sales_limit_product2"],
    ]
    target_inv = params["target_inventory_end"]

    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(
            profit[p] * mod.sales[p, t] - hold_cost * mod.inv[p, t]
            for p in products
            for t in periods
        )

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance0_rule(mod, p):
        return mod.prod[p, 0] == mod.sales[p, 0] + mod.inv[p, 0]

    model.balance0 = pyo.Constraint(products, rule=balance0_rule)

    def balance_rule(mod, p, t):
        return mod.inv[p, t - 1] + mod.prod[p, t] == mod.sales[p, t] + mod.inv[p, t]

    model.balance = pyo.Constraint(products, periods[1:], rule=balance_rule)

    def grind_rule(mod, t):
        return sum(mod.prod[p, t] * hours[p][0] for p in products) <= grind_cap

    model.grind_con = pyo.Constraint(periods, rule=grind_rule)

    def drill_rule(mod, t):
        return sum(mod.prod[p, t] * hours[p][1] for p in products) <= drill_cap

    model.drill_con = pyo.Constraint(periods, rule=drill_rule)

    def bore_rule(mod, t):
        return sum(mod.prod[p, t] * hours[p][2] for p in products) <= bore_cap

    model.bore_con = pyo.Constraint(periods, rule=bore_rule)

    def inv_limit_rule(mod, p, t):
        return mod.inv[p, t] <= max_inv

    model.inv_limit = pyo.Constraint(products, periods, rule=inv_limit_rule)

    def sales_limit_rule(mod, p, t):
        return mod.sales[p, t] <= sales_lim[p][t]

    model.sales_lim_con = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def target_rule(mod, p):
        return mod.inv[p, 4] == target_inv

    model.target_con = pyo.Constraint(products, rule=target_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}