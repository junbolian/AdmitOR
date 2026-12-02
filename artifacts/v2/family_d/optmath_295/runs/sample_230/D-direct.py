import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, 2)
    model.T = pyo.RangeSet(0, 5)

    model.prod = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)

    def objective_rule(m):
        sales_profit = sum(params["profit_per_unit"][p] * m.sales[p, t] for p in m.P for t in m.T)
        holding = params["holding_cost"] * sum(m.inv[p, t] for p in m.P for t in m.T)
        return sales_profit - holding
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def balance_rule(m, p, t):
        if t == 0:
            return m.prod[p, t] == m.sales[p, t] + m.inv[p, t]
        return m.inv[p, t - 1] + m.prod[p, t] == m.sales[p, t] + m.inv[p, t]
    model.inventory_balance = pyo.Constraint(model.P, model.T, rule=balance_rule)

    def sales_max_rule(m, p, t):
        return m.sales[p, t] <= params["max_sales"][p][t]
    model.sales_max = pyo.Constraint(model.P, model.T, rule=sales_max_rule)

    def inv_max_rule(m, p, t):
        return m.inv[p, t] <= params["max_inventory"][p]
    model.inv_max = pyo.Constraint(model.P, model.T, rule=inv_max_rule)

    def final_rule(m, p):
        return m.inv[p, 5] == params["final_inventory"][p]
    model.final_inv_req = pyo.Constraint(model.P, rule=final_rule)

    def grinder_rule(m, t):
        return sum(params["machine_hours_per_unit"][p][0] * m.prod[p, t] for p in m.P) <= params["grinder_hours"][t]
    model.grinder_capacity = pyo.Constraint(model.T, rule=grinder_rule)

    def drill_rule(m, t):
        return sum(params["machine_hours_per_unit"][p][1] * m.prod[p, t] for p in m.P) <= params["drill_hours"][t]
    model.drill_capacity = pyo.Constraint(model.T, rule=drill_rule)

    def borer_rule(m, t):
        return sum(params["machine_hours_per_unit"][p][2] * m.prod[p, t] for p in m.P) <= params["borer_hours"][t]
    model.borer_capacity = pyo.Constraint(model.T, rule=borer_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}