import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1, 2]
    periods = [0, 1, 2, 3]

    profit = params["profit_per_unit"]
    hold_cost = params["holding_cost"]
    grind_cap = params["grinder_capacity"]
    drill_cap = params["drill_capacity"]
    borer_cap = params["borer_capacity"]
    max_inv = params["max_inventory"]
    max_s0 = params["max_sales_p0"]
    max_s1 = params["max_sales_p1"]
    max_s2 = params["max_sales_p2"]
    final_inv = params["final_inventory_target"]
    g_time = [params["grinder_time_p0"], params["grinder_time_p1"], params["grinder_time_p2"]]
    d_time = [params["drill_time_p0"], params["drill_time_p1"], params["drill_time_p2"]]
    b_time = [params["borer_time_p0"], params["borer_time_p1"], params["borer_time_p2"]]

    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        revenue = pyo.quicksum(profit[p] * mdl.sales[p, t] for p in products for t in periods)
        holding = hold_cost * pyo.quicksum(mdl.inv[p, t] for p in products for t in periods)
        return revenue - holding
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def bal_init_rule(mdl, p):
        return mdl.prod[p, 0] == mdl.sales[p, 0] + mdl.inv[p, 0]
    model.balance_init = pyo.Constraint(products, rule=bal_init_rule)

    def bal_rule(mdl, p, t):
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]
    model.balance = pyo.Constraint(products, [1, 2, 3], rule=bal_rule)

    def final_rule(mdl, p):
        return mdl.inv[p, 3] == final_inv
    model.final_inventory = pyo.Constraint(products, rule=final_rule)

    def max_inv_rule(mdl, p, t):
        return mdl.inv[p, t] <= max_inv
    model.inv_capacity = pyo.Constraint(products, periods, rule=max_inv_rule)

    def sales0_rule(mdl, t):
        return mdl.sales[0, t] <= max_s0[t]
    model.sales_limit_p0 = pyo.Constraint(periods, rule=sales0_rule)

    def sales1_rule(mdl, t):
        return mdl.sales[1, t] <= max_s1[t]
    model.sales_limit_p1 = pyo.Constraint(periods, rule=sales1_rule)

    def sales2_rule(mdl, t):
        return mdl.sales[2, t] <= max_s2[t]
    model.sales_limit_p2 = pyo.Constraint(periods, rule=sales2_rule)

    # Tuple form (lb, expr, ub) avoids LinearExpression relational-operator bugs.
    def grind_rule(mdl, t):
        expr = pyo.quicksum(g_time[p] * mdl.prod[p, t] for p in products)
        return (None, expr, grind_cap)
    model.grinder_limit = pyo.Constraint(periods, rule=grind_rule)

    def drill_rule(mdl, t):
        expr = pyo.quicksum(d_time[p] * mdl.prod[p, t] for p in products)
        return (None, expr, drill_cap)
    model.drill_limit = pyo.Constraint(periods, rule=drill_rule)

    def borer_rule(mdl, t):
        cap = 0 if t == 2 else borer_cap
        expr = pyo.quicksum(b_time[p] * mdl.prod[p, t] for p in products)
        return (None, expr, cap)
    model.borer_limit = pyo.Constraint(periods, rule=borer_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}