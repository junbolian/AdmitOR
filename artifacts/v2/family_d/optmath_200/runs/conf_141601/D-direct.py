import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1]
    periods = [0, 1, 2, 3]
    model.P = pyo.Set(initialize=products)
    model.T = pyo.Set(initialize=periods)

    profit = {
        0: params["profit_per_unit_0"],
        1: params["profit_per_unit_1"],
    }
    hold = params["holding_cost_per_unit"]
    g_hrs = {
        0: params["grinder_hours_per_unit_0"],
        1: params["grinder_hours_per_unit_1"],
    }
    d_hrs = {
        0: params["drill_hours_per_unit_0"],
        1: params["drill_hours_per_unit_1"],
    }
    b_hrs = {
        0: params["borer_hours_per_unit_0"],
        1: params["borer_hours_per_unit_1"],
    }
    g_cap = params["grinder_capacity"]
    d_cap = params["drill_capacity"]
    b_cap = params["borer_capacity"]
    max_inv = params["max_inventory_per_product"]
    max_sales = {
        0: params["max_sales_product_0"],
        1: params["max_sales_product_1"],
    }
    term_inv = params["terminal_inventory_per_product"]

    model.prod = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        revenue = sum(profit[p] * mdl.sales[p, t] for p in mdl.P for t in mdl.T)
        holding = sum(hold * mdl.inv[p, t] for p in mdl.P for t in mdl.T)
        return revenue - holding

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance_rule(mdl, p, t):
        if t == 0:
            return mdl.prod[p, 0] == mdl.sales[p, 0] + mdl.inv[p, 0]
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]

    model.balance = pyo.Constraint(model.P, model.T, rule=balance_rule)

    def terminal_rule(mdl, p):
        return mdl.inv[p, 3] == term_inv

    model.terminal = pyo.Constraint(model.P, rule=terminal_rule)

    def inv_cap_rule(mdl, p, t):
        return mdl.inv[p, t] <= max_inv

    model.inv_cap = pyo.Constraint(model.P, model.T, rule=inv_cap_rule)

    def sales_cap_rule(mdl, p, t):
        return mdl.sales[p, t] <= max_sales[p][t]

    model.sales_cap = pyo.Constraint(model.P, model.T, rule=sales_cap_rule)

    def grinder_rule(mdl, t):
        return sum(g_hrs[p] * mdl.prod[p, t] for p in mdl.P) <= g_cap[t]

    model.grinder_cap = pyo.Constraint(model.T, rule=grinder_rule)

    def drill_rule(mdl, t):
        return sum(d_hrs[p] * mdl.prod[p, t] for p in mdl.P) <= d_cap[t]

    model.drill_cap = pyo.Constraint(model.T, rule=drill_rule)

    def borer_rule(mdl, t):
        return sum(b_hrs[p] * mdl.prod[p, t] for p in mdl.P) <= b_cap[t]

    model.borer_cap = pyo.Constraint(model.T, rule=borer_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}