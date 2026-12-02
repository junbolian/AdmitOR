import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1, 2]
    periods = [0, 1, 2, 3]

    model.produce = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sell = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.store = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    revenues = [
        params["revenue_product_0"],
        params["revenue_product_1"],
        params["revenue_product_2"],
    ]
    holding = params["holding_cost"]

    def objective_rule(m):
        return (
            sum(revenues[p] * m.sell[p, t] for p in products for t in periods)
            - holding * sum(m.store[p, t] for p in products for t in periods)
        )

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def balance_initial_rule(m, p):
        return m.produce[p, 0] == m.sell[p, 0] + m.store[p, 0]

    model.balance_initial = pyo.Constraint(products, rule=balance_initial_rule)

    def balance_rule(m, p, t):
        if t == 0:
            return pyo.Constraint.Skip
        return m.store[p, t - 1] + m.produce[p, t] == m.sell[p, t] + m.store[p, t]

    model.balance = pyo.Constraint(products, periods, rule=balance_rule)

    def final_inventory_rule(m, p):
        return m.store[p, 3] == params["final_inventory_required"]

    model.final_inventory = pyo.Constraint(products, rule=final_inventory_rule)

    def inventory_limit_rule(m, p, t):
        return m.store[p, t] <= params["max_inventory_per_product_per_period"]

    model.inventory_limit = pyo.Constraint(products, periods, rule=inventory_limit_rule)

    sales_limits = [
        params["sales_limit_p0"],
        params["sales_limit_p1"],
        params["sales_limit_p2"],
        params["sales_limit_p3"],
    ]

    def sales_limit_rule(m, p, t):
        return m.sell[p, t] <= sales_limits[t][p]

    model.sales_limit = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def borer_rule(m, t):
        return 2 * sum(m.produce[p, t] for p in products) <= params["borer_capacity_all_periods"]

    model.borer_capacity = pyo.Constraint(periods, rule=borer_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}