import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1]
    periods = [0, 1, 2, 3]

    profit = {0: params["profit_p0"], 1: params["profit_p1"]}
    holding_cost = params["holding_cost"]
    grinder_hours = params["grinder_hours_per_unit"]
    drill_hours = params["drill_hours_per_unit"]
    borer_hours = {
        0: params["borer_hours_per_unit_p0"],
        1: params["borer_hours_per_unit_p1"],
    }
    grinder_cap = params["grinder_capacity"]
    drill_cap = params["drill_capacity"]
    borer_cap = params["borer_capacity"]
    inv_limit = params["inventory_limit"]
    sales_limit = {
        0: params["sales_limit_p0"],
        1: params["sales_limit_p1"],
    }
    target_inv = params["target_inventory"]

    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(
            profit[p] * mdl.sales[p, t] - holding_cost * mdl.inv[p, t]
            for p in products
            for t in periods
        )

    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def balance_initial_rule(mdl, p):
        return mdl.prod[p, 0] == mdl.sales[p, 0] + mdl.inv[p, 0]

    model.balance_initial = pyo.Constraint(products, rule=balance_initial_rule)

    def balance_rule(mdl, p, t):
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]

    model.balance = pyo.Constraint(products, periods[1:], rule=balance_rule)

    def grinder_rule(mdl, t):
        return grinder_hours * (mdl.prod[0, t] + mdl.prod[1, t]) <= grinder_cap

    model.grinder_capacity = pyo.Constraint(periods, rule=grinder_rule)

    def drill_rule(mdl, t):
        return drill_hours * (mdl.prod[0, t] + mdl.prod[1, t]) <= drill_cap

    model.drill_capacity = pyo.Constraint(periods, rule=drill_rule)

    def borer_rule(mdl, t):
        return (
            borer_hours[0] * mdl.prod[0, t] + borer_hours[1] * mdl.prod[1, t]
            <= borer_cap
        )

    model.borer_capacity = pyo.Constraint(periods, rule=borer_rule)

    def inventory_limit_rule(mdl, p, t):
        return mdl.inv[p, t] <= inv_limit

    model.inventory_limit = pyo.Constraint(products, periods, rule=inventory_limit_rule)

    def sales_limit_rule(mdl, p, t):
        return mdl.sales[p, t] <= sales_limit[p][t]

    model.sales_limit = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def target_inventory_rule(mdl, p):
        return mdl.inv[p, 3] == target_inv

    model.target_inventory = pyo.Constraint(products, rule=target_inventory_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}