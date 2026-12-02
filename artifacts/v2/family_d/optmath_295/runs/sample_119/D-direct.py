import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    products = range(4)
    periods = range(6)
    machines = range(3)
    last_period = 5
    borer = 2

    profit = params["profit_per_unit"]
    hold_cost = params["holding_cost"]
    capacity = params["machine_capacity"]
    time_req = params["machine_time_req"]
    inv_limit = params["inventory_limit"]
    sales_lim = params["sales_limit"]
    target = params["target_inventory"]
    down_t = params["borer_downtime_period"]

    def at(seq, i):
        return seq[i] if hasattr(seq, "__getitem__") else seq

    model.produce = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sell = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        revenue = sum(profit[p] * mdl.sell[p, t] for p in products for t in periods)
        holding = hold_cost * sum(mdl.inventory[p, t] for p in products for t in periods)
        return revenue - holding

    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def balance_rule(mdl, p, t):
        if t == 0:
            return mdl.produce[p, t] == mdl.sell[p, t] + mdl.inventory[p, t]
        return (
            mdl.inventory[p, t - 1] + mdl.produce[p, t]
            == mdl.sell[p, t] + mdl.inventory[p, t]
        )

    model.balance_con = pyo.Constraint(products, periods, rule=balance_rule)

    def inventory_limit_rule(mdl, p, t):
        return mdl.inventory[p, t] <= at(inv_limit, p)

    model.inventory_limit_con = pyo.Constraint(products, periods, rule=inventory_limit_rule)

    def sales_limit_rule(mdl, p, t):
        return mdl.sell[p, t] <= sales_lim[p][t]

    model.sales_limit_con = pyo.Constraint(products, periods, rule=sales_limit_rule)

    def capacity_rule(mdl, mach, t):
        used = sum(time_req[mach][p] * mdl.produce[p, t] for p in products)
        if mach == borer and t == down_t:
            return used <= 0
        return used <= capacity[mach]

    model.capacity_con = pyo.Constraint(machines, periods, rule=capacity_rule)

    def target_rule(mdl, p):
        return mdl.inventory[p, last_period] == at(target, p)

    model.target_con = pyo.Constraint(products, rule=target_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}