import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    production_cost = params["production_cost"]
    startup_cost = params["startup_cost"]
    startup_scaling_factor = params["startup_scaling_factor"]
    machine_capacity = params["machine_capacity"]
    holding_cost = params["holding_cost"]
    backlog_cost = params["backlog_cost"]
    demand_period0 = params["demand_period0"]

    items = [0, 1, 2]
    periods = [0, 1, 2, 3, 4]
    demands = {
        (i, t): (demand_period0[i] if t == 0 else 0.0)
        for i in items
        for t in periods
    }

    model = pyo.ConcreteModel()
    model.I = pyo.Set(initialize=items)
    model.T = pyo.Set(initialize=periods)

    model.y = pyo.Var(model.I, model.T, domain=pyo.Binary)
    model.z = pyo.Var(model.I, model.T, domain=pyo.Binary)
    model.x = pyo.Var(model.I, model.T, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(model.I, model.T, domain=pyo.NonNegativeReals)
    model.back = pyo.Var(model.I, model.T, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return (
            sum(production_cost * mdl.y[i, t] for i in mdl.I for t in mdl.T)
            + sum(startup_cost * mdl.z[i, t] for i in mdl.I for t in mdl.T)
            + sum(holding_cost[i] * mdl.inv[i, t] for i in mdl.I for t in mdl.T)
            + sum(backlog_cost[i] * mdl.back[i, t] for i in mdl.I for t in mdl.T)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(mdl, i, t):
        prev_net = 0.0 if t == 0 else mdl.inv[i, t - 1] - mdl.back[i, t - 1]
        return prev_net + mdl.x[i, t] == demands[i, t] + mdl.inv[i, t] - mdl.back[i, t]

    model.balance = pyo.Constraint(model.I, model.T, rule=balance_rule)

    def one_item_rule(mdl, t):
        return sum(mdl.y[i, t] for i in mdl.I) <= 1

    model.one_item = pyo.Constraint(model.T, rule=one_item_rule)

    def prod_link_rule(mdl, i, t):
        return mdl.x[i, t] <= machine_capacity * mdl.y[i, t]

    model.prod_link = pyo.Constraint(model.I, model.T, rule=prod_link_rule)

    def startup_lower_rule(mdl, i, t):
        if t == 0:
            return mdl.z[i, t] >= mdl.y[i, t]
        return mdl.z[i, t] >= mdl.y[i, t] - mdl.y[i, t - 1]

    model.startup_lower = pyo.Constraint(model.I, model.T, rule=startup_lower_rule)

    def startup_upper_rule(mdl, i, t):
        return mdl.z[i, t] <= mdl.y[i, t]

    model.startup_upper = pyo.Constraint(model.I, model.T, rule=startup_upper_rule)

    def capacity_rule(mdl, t):
        return (
            sum(mdl.x[i, t] + startup_scaling_factor * mdl.z[i, t] for i in mdl.I)
            <= machine_capacity
        )

    model.capacity = pyo.Constraint(model.T, rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}