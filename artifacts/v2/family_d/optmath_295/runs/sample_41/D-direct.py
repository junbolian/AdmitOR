import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit_per_unit_sold"]
    hold_cost = params["inventory_holding_cost"]
    hours = params["machine_hours_per_unit"]
    cap = params["machine_capacity_per_period"]
    inv_cap = params["inventory_capacity_per_product"]
    sales_lim = params["sales_limit"]
    target = params["target_final_inventory"]

    products = range(3)
    periods = range(4)
    machines = range(3)

    model = pyo.ConcreteModel()

    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        sales_profit = sum(profit[p] * mdl.sales[p, t] for p in products for t in periods)
        holding = hold_cost * sum(mdl.inv[p, t] for p in products for t in periods)
        return sales_profit - holding

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def init_balance_rule(mdl, p):
        return mdl.prod[p, 0] == mdl.sales[p, 0] + mdl.inv[p, 0]

    model.init_balance = pyo.Constraint(products, rule=init_balance_rule)

    def balance_rule(mdl, p, t):
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]

    model.balance = pyo.Constraint(products, range(1, 4), rule=balance_rule)

    def machine_rule(mdl, mach, t):
        return sum(hours[mach][p] * mdl.prod[p, t] for p in products) <= cap[mach]

    model.machine_cap = pyo.Constraint(machines, periods, rule=machine_rule)

    def inv_cap_rule(mdl, p, t):
        return mdl.inv[p, t] <= inv_cap

    model.inv_cap_con = pyo.Constraint(products, periods, rule=inv_cap_rule)

    def sales_lim_rule(mdl, p, t):
        return mdl.sales[p, t] <= sales_lim[p][t]

    model.sales_lim_con = pyo.Constraint(products, periods, rule=sales_lim_rule)

    def final_inv_rule(mdl, p):
        return mdl.inv[p, 3] == target[p]

    model.final_inv = pyo.Constraint(products, rule=final_inv_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}