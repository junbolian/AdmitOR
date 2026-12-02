import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = range(3)
    weeks = range(8)
    demand = params["demand"]
    prod_cost = params["prod_cost"]
    setup_cost = params["setup_cost"]
    hold_cost = params["hold_cost"]
    res_usage = params["res_usage"]
    res_capacity = params["res_capacity"]
    prod_max = params["prod_max"]
    initial_inventory = params["initial_inventory"]
    model.prod_qty = pyo.Var(products, weeks, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(products, weeks, domain=pyo.NonNegativeReals)
    model.setup = pyo.Var(products, weeks, domain=pyo.Binary)

    def objective_rule(mod):
        return sum(
            prod_cost[p][t] * mod.prod_qty[p, t]
            + setup_cost[p][t] * mod.setup[p, t]
            + hold_cost * mod.inventory[p, t]
            for p in products
            for t in weeks
        )
    model.cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def inventory_balance_rule(mod, p, t):
        if t == 0:
            prev_inv = initial_inventory[p]
        else:
            prev_inv = mod.inventory[p, t - 1]
        return prev_inv + mod.prod_qty[p, t] - mod.inventory[p, t] == demand[p][t]
    model.inventory_balance = pyo.Constraint(products, weeks, rule=inventory_balance_rule)

    def resource_rule(mod, t):
        return sum(res_usage[p] * mod.prod_qty[p, t] for p in products) <= res_capacity[t]
    model.resource_limit = pyo.Constraint(weeks, rule=resource_rule)

    def production_limit_rule(mod, p, t):
        return mod.prod_qty[p, t] <= prod_max[p][t] * mod.setup[p, t]
    model.production_limit = pyo.Constraint(products, weeks, rule=production_limit_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.cost))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}