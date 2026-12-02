import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_per_unit = params["profit_per_unit"]
    holding_cost_per_unit = params["holding_cost_per_unit"]
    machine_capacity_grinder = params["machine_capacity_grinder"]
    machine_capacity_drill = params["machine_capacity_drill"]
    machine_capacity_borer = params["machine_capacity_borer"]
    prod_time_grinder = params["prod_time_grinder"]
    prod_time_drill = params["prod_time_drill"]
    prod_time_borer = params["prod_time_borer"]
    inventory_capacity = params["inventory_capacity"]
    sales_limit_prod0 = params["sales_limit_prod0"]
    sales_limit_prod1 = params["sales_limit_prod1"]
    target_inventory = params["target_inventory"]

    model = pyo.ConcreteModel()
    P = [0, 1]
    T = [0, 1, 2, 3]

    model.production = pyo.Var(P, T, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(P, T, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(P, T, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(
            profit_per_unit[p] * mdl.sales[p, t] - holding_cost_per_unit * mdl.inventory[p, t]
            for p in P for t in T
        )
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def initial_balance_rule(mdl, p):
        return mdl.production[p, 0] == mdl.sales[p, 0] + mdl.inventory[p, 0]
    model.initial_balance = pyo.Constraint(P, rule=initial_balance_rule)

    def inventory_balance_rule(mdl, p, t):
        return mdl.inventory[p, t - 1] + mdl.production[p, t] == mdl.sales[p, t] + mdl.inventory[p, t]
    model.inventory_balance = pyo.Constraint(P, [1, 2, 3], rule=inventory_balance_rule)

    def grinder_capacity_rule(mdl, t):
        return sum(prod_time_grinder[p] * mdl.production[p, t] for p in P) <= machine_capacity_grinder
    model.grinder_capacity = pyo.Constraint(T, rule=grinder_capacity_rule)

    def drill_capacity_rule(mdl, t):
        return sum(prod_time_drill[p] * mdl.production[p, t] for p in P) <= machine_capacity_drill
    model.drill_capacity = pyo.Constraint(T, rule=drill_capacity_rule)

    def borer_capacity_rule(mdl, t):
        return sum(prod_time_borer[p] * mdl.production[p, t] for p in P) <= machine_capacity_borer
    model.borer_capacity = pyo.Constraint(T, rule=borer_capacity_rule)

    def inventory_limit_rule(mdl, p, t):
        return mdl.inventory[p, t] <= inventory_capacity
    model.inventory_limit = pyo.Constraint(P, T, rule=inventory_limit_rule)

    def sales_limit_0_rule(mdl, t):
        return mdl.sales[0, t] <= sales_limit_prod0[t]
    model.sales_limit_0 = pyo.Constraint(T, rule=sales_limit_0_rule)

    def sales_limit_1_rule(mdl, t):
        return mdl.sales[1, t] <= sales_limit_prod1[t]
    model.sales_limit_1 = pyo.Constraint(T, rule=sales_limit_1_rule)

    def target_inventory_rule(mdl, p):
        try:
            req = target_inventory[p]
        except TypeError:
            req = target_inventory
        return mdl.inventory[p, 3] == req
    model.target_inv_con = pyo.Constraint(P, rule=target_inventory_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}