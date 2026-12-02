import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit_per_unit"]
    hold_cost = params["holding_cost_per_unit_month"]
    hours_grinder = params["machine_hours_grinder"]
    hours_drill = params["machine_hours_drill"]
    hours_borer = params["machine_hours_borer"]
    time_grinder = params["machine_time_grinder"]
    time_drill = params["machine_time_drill"]
    time_borer = params["machine_time_borer"]
    max_inv = params["max_inventory"]
    sales_lim = params["sales_limit"]
    target_inv = params["target_final_inventory"]

    model = pyo.ConcreteModel()
    products = [0, 1, 2]
    months = [0, 1, 2, 3]

    model.prod = pyo.Var(products, months, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, months, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, months, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        revenue = sum(profit[p] * mdl.sales[p, t] for p in products for t in months)
        holding = hold_cost * sum(mdl.inv[p, t] for p in products for t in months)
        return revenue - holding
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def balance_month0(mdl, p):
        return mdl.prod[p, 0] == mdl.sales[p, 0] + mdl.inv[p, 0]
    model.balance0 = pyo.Constraint(products, rule=balance_month0)

    def balance_later(mdl, p, t):
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]
    model.balance = pyo.Constraint(products, [1, 2, 3], rule=balance_later)

    def cap_grinder(mdl, t):
        return sum(time_grinder[p] * mdl.prod[p, t] for p in products) <= hours_grinder[t]
    model.cap_grinder = pyo.Constraint(months, rule=cap_grinder)

    def cap_drill(mdl, t):
        return sum(time_drill[p] * mdl.prod[p, t] for p in products) <= hours_drill[t]
    model.cap_drill = pyo.Constraint(months, rule=cap_drill)

    def cap_borer(mdl, t):
        return sum(time_borer[p] * mdl.prod[p, t] for p in products) <= hours_borer[t]
    model.cap_borer = pyo.Constraint(months, rule=cap_borer)

    def inv_limit(mdl, p, t):
        return mdl.inv[p, t] <= max_inv
    model.inv_limit = pyo.Constraint(products, months, rule=inv_limit)

    def sales_limit_rule(mdl, p, t):
        return mdl.sales[p, t] <= sales_lim[p][t]
    model.sales_limit = pyo.Constraint(products, months, rule=sales_limit_rule)

    def final_inventory(mdl, p):
        return mdl.inv[p, 3] == target_inv[p]
    model.final_inventory = pyo.Constraint(products, rule=final_inventory)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}