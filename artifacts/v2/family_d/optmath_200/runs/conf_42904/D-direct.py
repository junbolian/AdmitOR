import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_per_unit = params["profit_per_unit"]
    holding_cost = params["holding_cost"]
    machine_capacity = params["machine_capacity"]
    time_grinders = params["time_grinders"]
    time_drills = params["time_drills"]
    time_borers = params["time_borers"]
    inventory_limit = params["inventory_limit"]
    sales_limit = params["sales_limit"]
    target_inventory = params["target_inventory"]

    P = range(4)
    T = range(6)

    model = pyo.ConcreteModel()

    model.production = pyo.Var(P, T, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(P, T, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(P, T, domain=pyo.NonNegativeReals)

    def profit_rule(mod):
        revenue = sum(profit_per_unit[p] * mod.sales[p, t] for p in P for t in T)
        holding = sum(holding_cost * mod.inventory[p, t] for p in P for t in T)
        return revenue - holding

    model.total_profit = pyo.Objective(rule=profit_rule, sense=pyo.maximize)

    def init_balance_rule(mod, p):
        return mod.production[p, 0] == mod.sales[p, 0] + mod.inventory[p, 0]

    model.init_balance = pyo.Constraint(P, rule=init_balance_rule)

    def balance_rule(mod, p, t):
        return mod.inventory[p, t - 1] + mod.production[p, t] == mod.sales[p, t] + mod.inventory[p, t]

    model.balance = pyo.Constraint(P, range(1, 6), rule=balance_rule)

    def grinder_rule(mod, t):
        return sum(time_grinders[p] * mod.production[p, t] for p in P) <= machine_capacity[0]

    model.grinder_cap = pyo.Constraint(T, rule=grinder_rule)

    def drill_rule(mod, t):
        return sum(time_drills[p] * mod.production[p, t] for p in P) <= machine_capacity[1]

    model.drill_cap = pyo.Constraint(T, rule=drill_rule)

    def borer_rule(mod, t):
        return sum(time_borers[p] * mod.production[p, t] for p in P) <= machine_capacity[2]

    model.borer_cap = pyo.Constraint(T, rule=borer_rule)

    def inv_limit_rule(mod, p, t):
        return mod.inventory[p, t] <= inventory_limit[p]

    model.inv_capacity = pyo.Constraint(P, T, rule=inv_limit_rule)

    def sales_limit_rule(mod, p, t):
        return mod.sales[p, t] <= sales_limit[p][t]

    model.sales_capacity = pyo.Constraint(P, T, rule=sales_limit_rule)

    def target_rule(mod, p):
        return mod.inventory[p, 5] == target_inventory[p]

    model.end_inventory = pyo.Constraint(P, rule=target_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_profit))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}