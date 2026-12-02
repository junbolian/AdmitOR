import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1, 2]
    periods = [0, 1, 2, 3]

    model.produce = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sell = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def profit_rule(m):
        revenue = sum(
            params["profit_per_unit"][p] * m.sell[p, t]
            for p in products for t in periods
        )
        holding = params["holding_cost"] * sum(
            m.inv[p, t] for p in products for t in periods
        )
        return revenue - holding

    model.total_profit = pyo.Objective(rule=profit_rule, sense=pyo.maximize)

    def balance_rule(m, p, t):
        if t == 0:
            return m.produce[p, t] == m.sell[p, t] + m.inv[p, t]
        return m.inv[p, t - 1] + m.produce[p, t] == m.sell[p, t] + m.inv[p, t]

    model.balance = pyo.Constraint(products, periods, rule=balance_rule)

    def final_inv_rule(m, p):
        return m.inv[p, 3] == params["final_inventory"][p]

    model.final_inventory_con = pyo.Constraint(products, rule=final_inv_rule)

    def max_inv_rule(m, p, t):
        return m.inv[p, t] <= params["max_inventory"]

    model.max_inventory_con = pyo.Constraint(products, periods, rule=max_inv_rule)

    def max_sales_rule(m, p, t):
        return m.sell[p, t] <= params["max_sales"][t][p]

    model.max_sales_con = pyo.Constraint(products, periods, rule=max_sales_rule)

    def grinder_rule(m, t):
        return (
            sum(params["grinder_time"][p] * m.produce[p, t] for p in products)
            <= params["grinder_capacity"]
        )

    model.grinder_con = pyo.Constraint(periods, rule=grinder_rule)

    def drill_rule(m, t):
        return (
            sum(params["drill_time"][p] * m.produce[p, t] for p in products)
            <= params["drill_capacity"][t]
        )

    model.drill_con = pyo.Constraint(periods, rule=drill_rule)

    def borer_rule(m, t):
        return (
            sum(params["borer_time"][p] * m.produce[p, t] for p in products)
            <= params["borer_capacity"][t]
        )

    model.borer_con = pyo.Constraint(periods, rule=borer_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_profit))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "solve failed"}