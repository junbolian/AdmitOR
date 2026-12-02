import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    production_cost = params["production_cost"]
    holding_cost = params["holding_cost"]
    backlog_cost = params["backlog_cost"]
    setup_cost = params["setup_cost"]
    production_capacity = params["production_capacity"]
    demand = params["demand"]
    T = params["period_count"]

    model = pyo.ConcreteModel()
    model.periods = pyo.RangeSet(0, T - 1)

    model.produce = pyo.Var(model.periods, domain=pyo.NonNegativeReals)
    model.setup = pyo.Var(model.periods, domain=pyo.Binary)
    model.inv = pyo.Var(model.periods, domain=pyo.NonNegativeReals)
    model.back = pyo.Var(model.periods, domain=pyo.NonNegativeReals)

    def objective_rule(m):
        return sum(
            production_cost[t] * m.produce[t]
            + holding_cost[t] * m.inv[t]
            + backlog_cost[t] * m.back[t]
            + setup_cost[t] * m.setup[t]
            for t in m.periods
        )

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def capacity_rule(m, t):
        return m.produce[t] <= production_capacity * m.setup[t]

    model.capacity = pyo.Constraint(model.periods, rule=capacity_rule)

    def balance_rule(m, t):
        prev_inv = 0 if t == 0 else m.inv[t - 1]
        prev_back = 0 if t == 0 else m.back[t - 1]
        return prev_inv + m.produce[t] + m.back[t] == demand[t] + m.inv[t] + prev_back

    model.balance = pyo.Constraint(model.periods, rule=balance_rule)

    model.terminal_inv = pyo.Constraint(expr=model.inv[T - 1] == 0)
    model.terminal_back = pyo.Constraint(expr=model.back[T - 1] == 0)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}