import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_per_unit = params["profit_per_unit"]
    holding_cost_per_unit = params["holding_cost_per_unit"]
    machine_hours_grinders = params["machine_hours_grinders"]
    machine_hours_drills = params["machine_hours_drills"]
    machine_hours_borers = params["machine_hours_borers"]
    borer_hours_period0 = params["borer_hours_period0"]
    time_per_unit = params["time_per_unit"]
    inventory_capacity = params["inventory_capacity"]
    sales_limit = params["sales_limit"]
    target_inventory_end = params["target_inventory_end"]

    model = pyo.ConcreteModel()
    products = range(4)
    periods = range(5)

    model.production = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def objective_rule(mod):
        return sum(
            profit_per_unit[p] * mod.sales[p, t] - holding_cost_per_unit * mod.inventory[p, t]
            for p in products for t in periods
        )
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def balance_rule(mod, p, t):
        if t == 0:
            return mod.production[p, t] == mod.sales[p, t] + mod.inventory[p, t]
        return mod.inventory[p, t - 1] + mod.production[p, t] == mod.sales[p, t] + mod.inventory[p, t]
    model.balance = pyo.Constraint(products, periods, rule=balance_rule)

    def grinder_capacity_rule(mod, t):
        return sum(time_per_unit[p][0] * mod.production[p, t] for p in products) <= machine_hours_grinders
    model.grinder_capacity = pyo.Constraint(periods, rule=grinder_capacity_rule)

    def drill_capacity_rule(mod, t):
        return sum(time_per_unit[p][1] * mod.production[p, t] for p in products) <= machine_hours_drills
    model.drill_capacity = pyo.Constraint(periods, rule=drill_capacity_rule)

    def borer_capacity_rule(mod, t):
        limit = borer_hours_period0 if t == 0 else machine_hours_borers
        return sum(time_per_unit[p][2] * mod.production[p, t] for p in products) <= limit
    model.borer_capacity = pyo.Constraint(periods, rule=borer_capacity_rule)

    def inventory_limit_rule(mod, p, t):
        return mod.inventory[p, t] <= inventory_capacity
    model.inventory_limit = pyo.Constraint(products, periods, rule=inventory_limit_rule)

    def sales_limit_rule(mod, p, t):
        return mod.sales[p, t] <= sales_limit[p][t]
    model.sales_limit_con = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def target_inventory_rule(mod, p):
        return mod.inventory[p, 4] == target_inventory_end[p]
    model.target_inventory = pyo.Constraint(products, rule=target_inventory_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}