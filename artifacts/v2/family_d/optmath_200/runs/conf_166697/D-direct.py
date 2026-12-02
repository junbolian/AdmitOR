import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1]
    periods = [0, 1, 2]
    model.P = pyo.Set(initialize=products)
    model.T = pyo.Set(initialize=periods)

    setup_cost = params["setup_cost"]
    startup_cost = params["startup_cost"]
    capacity = params["capacity"]
    startup_time = params["startup_time"]
    hold_cost = {0: params["holding_cost_P0"], 1: params["holding_cost_P1"]}
    back_cost = {0: params["backlog_cost_P0"], 1: params["backlog_cost_P1"]}
    demand = {
        (0, 0): params["demand_P0_P0"],
        (1, 0): params["demand_P1_P0"],
        (0, 1): params["demand_P0_P1"],
        (1, 1): params["demand_P1_P1"],
        (0, 2): params["demand_P0_P2"],
        (1, 2): params["demand_P1_P2"],
    }

    model.y = pyo.Var(model.P, model.T, domain=pyo.Binary)
    model.z = pyo.Var(model.P, model.T, domain=pyo.Binary)
    model.x = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)
    model.back = pyo.Var(model.P, model.T, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            setup_cost * mdl.y[p, t]
            + startup_cost * mdl.z[p, t]
            + hold_cost[p] * mdl.inv[p, t]
            + back_cost[p] * mdl.back[p, t]
            for p in products
            for t in periods
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def one_product_rule(mdl, t):
        return sum(mdl.y[p, t] for p in products) <= 1

    model.one_product = pyo.Constraint(model.T, rule=one_product_rule)

    def capacity_rule(mdl, t):
        return (
            sum(mdl.x[p, t] for p in products)
            + startup_time * sum(mdl.z[p, t] for p in products)
            <= capacity
        )

    model.capacity_con = pyo.Constraint(model.T, rule=capacity_rule)

    def produce_only_if_setup_rule(mdl, p, t):
        return mdl.x[p, t] <= capacity * mdl.y[p, t]

    model.produce_link = pyo.Constraint(model.P, model.T, rule=produce_only_if_setup_rule)

    def startup_only_if_setup_rule(mdl, p, t):
        return mdl.z[p, t] <= mdl.y[p, t]

    model.startup_link = pyo.Constraint(model.P, model.T, rule=startup_only_if_setup_rule)

    def startup_period0_rule(mdl, p):
        return mdl.z[p, 0] >= mdl.y[p, 0]

    model.startup_period0 = pyo.Constraint(model.P, rule=startup_period0_rule)

    def startup_later_rule(mdl, p, t):
        if t == 0:
            return pyo.Constraint.Skip
        return mdl.z[p, t] >= mdl.y[p, t] - mdl.y[p, t - 1]

    model.startup_later = pyo.Constraint(model.P, model.T, rule=startup_later_rule)

    def balance_rule(mdl, p, t):
        prev_inv = 0 if t == 0 else mdl.inv[p, t - 1]
        prev_back = 0 if t == 0 else mdl.back[p, t - 1]
        return prev_inv + mdl.x[p, t] + mdl.back[p, t] == demand[p, t] + mdl.inv[p, t] + prev_back

    model.balance = pyo.Constraint(model.P, model.T, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}