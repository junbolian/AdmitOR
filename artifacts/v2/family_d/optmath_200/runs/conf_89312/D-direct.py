import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    months = [1, 2, 3, 4, 5]
    model.months = pyo.Set(initialize=months)

    demand = params["demand"]
    prod_cost = params["production_cost"]
    inv_cost = params["inventory_cost"]
    back_cost = params["backlog_cost"]
    setup_cost = params["setup_cost"]
    capacity = params["production_capacity"]

    model.OrderedAmount = pyo.Var(model.months, within=pyo.NonNegativeReals)
    model.EndingInventory = pyo.Var(model.months, within=pyo.NonNegativeReals)
    model.BackloggedAmount = pyo.Var(model.months, within=pyo.NonNegativeReals)
    model.OrderIsPlaced = pyo.Var(model.months, within=pyo.Binary)

    def balance_rule(m, t):
        prev_inv = 0 if t == 1 else m.EndingInventory[t - 1]
        prev_back = 0 if t == 1 else m.BackloggedAmount[t - 1]
        return (m.OrderedAmount[t] + prev_inv + m.BackloggedAmount[t]
                == demand[t - 1] + m.EndingInventory[t] + prev_back)

    model.balance = pyo.Constraint(model.months, rule=balance_rule)
    model.final_inventory = pyo.Constraint(expr=model.EndingInventory[5] == 0)
    model.final_backlog = pyo.Constraint(expr=model.BackloggedAmount[5] == 0)

    def capacity_rule(m, t):
        return m.OrderedAmount[t] <= capacity * m.OrderIsPlaced[t]

    model.capacity_con = pyo.Constraint(model.months, rule=capacity_rule)

    def objective_rule(m):
        return sum(
            prod_cost[t - 1] * m.OrderedAmount[t]
            + inv_cost[t - 1] * m.EndingInventory[t]
            + back_cost[t - 1] * m.BackloggedAmount[t]
            + setup_cost[t - 1] * m.OrderIsPlaced[t]
            for t in months
        )

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}