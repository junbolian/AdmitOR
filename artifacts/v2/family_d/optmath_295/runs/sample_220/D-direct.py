import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    hubs = [0, 1, 2, 3, 4]
    net_demand = {
        0: params["demand_hub0"],
        1: params["demand_hub1"],
        2: -params["supply_hub2"],
        3: -params["supply_hub3"],
        4: -params["supply_hub4"]
    }
    arcs_list = [(i, j) for i in hubs for j in hubs if i != j]
    model.hubs = pyo.Set(initialize=hubs)
    model.arcs = pyo.Set(initialize=arcs_list, dimen=2)
    n_arcs = len(arcs_list)
    f_range = params["fixed_cost_range"]
    v_range = params["variable_cost_range"]
    c_range = params["capacity_range"]
    fixed_cost = {}
    var_cost = {}
    cap = {}
    for idx, (i, j) in enumerate(arcs_list):
        frac = idx / (n_arcs - 1.0) if n_arcs > 1 else 0.0
        fixed_cost[i, j] = f_range[0] + (f_range[1] - f_range[0]) * frac
        var_cost[i, j] = v_range[0] + (v_range[1] - v_range[0]) * frac
        cap[i, j] = c_range[0] + (c_range[1] - c_range[0]) * frac
    model.flow = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)
    model.establish = pyo.Var(model.arcs, domain=pyo.Binary)
    def objective_rule(mod):
        return sum(fixed_cost[i, j] * mod.establish[i, j] + var_cost[i, j] * mod.flow[i, j]
                   for i, j in mod.arcs)
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)
    def capacity_rule(mod, i, j):
        return mod.flow[i, j] <= cap[i, j] * mod.establish[i, j]
    model.capacity_limit = pyo.Constraint(model.arcs, rule=capacity_rule)
    def flow_balance_rule(mod, h):
        inflow = sum(mod.flow[i, h] for i in mod.hubs if i != h)
        outflow = sum(mod.flow[h, j] for j in mod.hubs if j != h)
        return inflow - outflow == net_demand[h]
    model.flow_balance = pyo.Constraint(model.hubs, rule=flow_balance_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}