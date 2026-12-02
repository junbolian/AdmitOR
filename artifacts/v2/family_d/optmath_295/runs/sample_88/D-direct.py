import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit_per_unit"]
    holding = params["holding_cost_per_unit_per_period"]
    hours = params["machine_hours_per_unit"]
    capacity = params["machine_capacity_per_period"]
    max_inv = params["max_inventory_per_period"]
    sales_lim = [params["sales_limit_product0"], params["sales_limit_product1"]]
    target = params["target_final_inventory"]

    model = pyo.ConcreteModel()
    model.P = pyo.Set(initialize=[0, 1])
    model.T = pyo.Set(initialize=[0, 1, 2, 3])
    model.M = pyo.Set(initialize=[0, 1, 2])
    model.T_later = pyo.Set(initialize=[1, 2, 3])

    model.production = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            profit[p] * mdl.sales[p, t] - holding * mdl.inventory[p, t]
            for p in mdl.P for t in mdl.T
        )
    model.total_profit = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance_init_rule(mdl, p):
        return mdl.production[p, 0] == mdl.sales[p, 0] + mdl.inventory[p, 0]
    model.balance_init = pyo.Constraint(model.P, rule=balance_init_rule)

    def balance_rule(mdl, p, t):
        return (
            mdl.inventory[p, t - 1] + mdl.production[p, t]
            == mdl.sales[p, t] + mdl.inventory[p, t]
        )
    model.balance = pyo.Constraint(model.P, model.T_later, rule=balance_rule)

    def capacity_rule(mdl, mach, t):
        return sum(hours[mach][p] * mdl.production[p, t] for p in mdl.P) <= capacity[mach]
    model.machine_capacity = pyo.Constraint(model.M, model.T, rule=capacity_rule)

    def inv_limit_rule(mdl, p, t):
        return mdl.inventory[p, t] <= max_inv[p]
    model.inventory_limit = pyo.Constraint(model.P, model.T, rule=inv_limit_rule)

    def sales_limit_rule(mdl, p, t):
        return mdl.sales[p, t] <= sales_lim[p][t]
    model.sales_limit = pyo.Constraint(model.P, model.T, rule=sales_limit_rule)

    def final_inventory_rule(mdl, p):
        return mdl.inventory[p, 3] == target[p]
    model.final_inventory = pyo.Constraint(model.P, rule=final_inventory_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_profit))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}