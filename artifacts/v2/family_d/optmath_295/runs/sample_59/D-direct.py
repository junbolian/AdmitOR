import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_setup_cost = params["fixed_setup_cost"]
    variable_production_cost = params["variable_production_cost"]
    inventory_holding_cost = params["inventory_holding_cost"]
    backlogging_cost = params["backlogging_cost"]
    demand = params["demand"]
    production_capacity = params["production_capacity"]

    model = pyo.ConcreteModel()
    model.T = pyo.Set(initialize=range(1, 7))

    model.y = pyo.Var(model.T, domain=pyo.Binary)
    model.x = pyo.Var(model.T, domain=pyo.NonNegativeReals)
    model.I = pyo.Var(model.T, domain=pyo.NonNegativeReals)
    model.B = pyo.Var(model.T, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(
            fixed_setup_cost[t - 1] * m.y[t]
            + variable_production_cost[t - 1] * m.x[t]
            + inventory_holding_cost[t - 1] * m.I[t]
            + backlogging_cost[t - 1] * m.B[t]
            for t in m.T
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(m, t):
        return m.x[t] <= production_capacity * m.y[t]
    model.cap = pyo.Constraint(model.T, rule=cap_rule)

    def balance_rule(m, t):
        I_prev = m.I[t - 1] if t > 1 else 0.0
        B_prev = m.B[t - 1] if t > 1 else 0.0
        return I_prev + m.x[t] + m.B[t] == demand[t - 1] + m.I[t] + B_prev
    model.balance = pyo.Constraint(model.T, rule=balance_rule)

    model.final_I = pyo.Constraint(expr=model.I[6] == 0)
    model.final_B = pyo.Constraint(expr=model.B[6] == 0)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}