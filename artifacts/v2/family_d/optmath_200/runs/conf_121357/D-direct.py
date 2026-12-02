import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_per_unit = params["profit_per_unit"]
    holding_cost = params["holding_cost"]
    grinder_capacity = params["grinder_capacity"]
    drill_capacity = params["drill_capacity"]
    borer_capacity = params["borer_capacity"]
    machine_time = params["machine_time"]
    max_inventory = params["max_inventory"]
    max_sales = params["max_sales"]
    final_inventory = params["final_inventory"]

    model = pyo.ConcreteModel()
    products = range(4)
    periods = range(6)

    model.prod = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return (
            sum(profit_per_unit[p] * mdl.sales[p, t] for p in products for t in periods)
            - holding_cost * sum(mdl.inv[p, t] for p in products for t in periods)
        )
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance_first(mdl, p):
        return mdl.prod[p, 0] == mdl.sales[p, 0] + mdl.inv[p, 0]
    model.balance_first = pyo.Constraint(products, rule=balance_first)

    def balance_later(mdl, p, t):
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]
    model.balance_later = pyo.Constraint(products, range(1, 6), rule=balance_later)

    def ending_inventory(mdl, p):
        return mdl.inv[p, 5] == final_inventory[p]
    model.ending_inventory = pyo.Constraint(products, rule=ending_inventory)

    # machine_time[product][machine]: 0=grinder, 1=drill, 2=borer
    def grinder_rule(mdl, t):
        return sum(machine_time[p][0] * mdl.prod[p, t] for p in products) <= grinder_capacity[t]
    model.grinder_rule = pyo.Constraint(periods, rule=grinder_rule)

    def drill_rule(mdl, t):
        return sum(machine_time[p][1] * mdl.prod[p, t] for p in products) <= drill_capacity[t]
    model.drill_rule = pyo.Constraint(periods, rule=drill_rule)

    def borer_rule(mdl, t):
        return sum(machine_time[p][2] * mdl.prod[p, t] for p in products) <= borer_capacity[t]
    model.borer_rule = pyo.Constraint(periods, rule=borer_rule)

    def inv_limit(mdl, p, t):
        return mdl.inv[p, t] <= max_inventory
    model.inv_limit = pyo.Constraint(products, periods, rule=inv_limit)

    def sales_limit(mdl, p, t):
        return mdl.sales[p, t] <= max_sales[p][t]
    model.sales_limit = pyo.Constraint(products, periods, rule=sales_limit)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}