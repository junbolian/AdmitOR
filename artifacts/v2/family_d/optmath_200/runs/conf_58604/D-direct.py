import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, 2)
    model.T = pyo.RangeSet(0, 3)
    model.M = pyo.RangeSet(0, 2)

    profit = params["profit_per_unit"]
    hold = params["holding_cost_per_unit_per_period"]
    mach_cap = params["machine_capacity"]
    proc_time = params["processing_time"]
    max_inv = params["max_inventory"]
    max_sales = params["max_sales"]
    target_inv = params["target_final_inventory"]

    model.produce = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return (
            sum(profit[p] * m.sales[p, t] for p in m.P for t in m.T)
            - sum(hold * m.inventory[p, t] for p in m.P for t in m.T)
        )
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance_rule(m, p, t):
        if t == 0:
            return m.produce[p, t] == m.sales[p, t] + m.inventory[p, t]
        return m.inventory[p, t - 1] + m.produce[p, t] == m.sales[p, t] + m.inventory[p, t]
    model.balance = pyo.Constraint(model.P, model.T, rule=balance_rule)

    def cap_rule(m, mach, t):
        return sum(proc_time[mach][p] * m.produce[p, t] for p in m.P) <= mach_cap[mach][t]
    model.machine_cap = pyo.Constraint(model.M, model.T, rule=cap_rule)

    def inv_max_rule(m, p, t):
        return m.inventory[p, t] <= max_inv
    model.inv_limit = pyo.Constraint(model.P, model.T, rule=inv_max_rule)

    def sales_max_rule(m, p, t):
        return m.sales[p, t] <= max_sales[p][t]
    model.sales_limit = pyo.Constraint(model.P, model.T, rule=sales_max_rule)

    def target_rule(m, p):
        return m.inventory[p, 3] == target_inv
    model.final_target = pyo.Constraint(model.P, rule=target_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}