import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = [params["profit0"], params["profit1"]]
    hold_cost = [params["hold_cost0"], params["hold_cost1"]]
    inv_cap = params["inv_cap"]
    sales_max = [params["sales_max0"], params["sales_max1"]]
    grinder_hours = [params["grinder_hours0"], params["grinder_hours1"]]
    grinder_cap = params["grinder_cap"]
    drill_hours = [params["drill_hours0"], params["drill_hours1"]]
    drill_cap = params["drill_cap"]
    borer_hours = [params["borer_hours0"], params["borer_hours1"]]
    borer_cap = params["borer_cap"]
    final_inv_target = params["final_inv_target"]

    model = pyo.ConcreteModel()
    products = [0, 1]
    periods = [0, 1, 2, 3]

    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(
            profit[p] * mod.sales[p, t] - hold_cost[p] * mod.inv[p, t]
            for p in products for t in periods
        )
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance0_rule(mod, p):
        return mod.prod[p, 0] == mod.sales[p, 0] + mod.inv[p, 0]
    model.balance0 = pyo.Constraint(products, rule=balance0_rule)

    def balance_rule(mod, p, t):
        return mod.inv[p, t - 1] + mod.prod[p, t] == mod.sales[p, t] + mod.inv[p, t]
    model.balance = pyo.Constraint(products, [1, 2, 3], rule=balance_rule)

    def inv_cap_rule(mod, p, t):
        return mod.inv[p, t] <= inv_cap
    model.inv_capacity = pyo.Constraint(products, periods, rule=inv_cap_rule)

    def sales_limit_rule(mod, p, t):
        return mod.sales[p, t] <= sales_max[p][t]
    model.sales_limit = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def grinder_rule(mod, t):
        return sum(grinder_hours[p] * mod.prod[p, t] for p in products) <= grinder_cap[t]
    model.grinder_limit = pyo.Constraint(periods, rule=grinder_rule)

    def drill_rule(mod, t):
        return sum(drill_hours[p] * mod.prod[p, t] for p in products) <= drill_cap[t]
    model.drill_limit = pyo.Constraint(periods, rule=drill_rule)

    def borer_rule(mod, t):
        return sum(borer_hours[p] * mod.prod[p, t] for p in products) <= borer_cap[t]
    model.borer_limit = pyo.Constraint(periods, rule=borer_rule)

    def final_inv_rule(mod, p):
        return mod.inv[p, 3] == final_inv_target
    model.final_inventory = pyo.Constraint(products, rule=final_inv_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}