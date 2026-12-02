import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    producers = [0, 1, 2]
    contracts = [0, 1, 2, 3]
    capacity = {
        0: params["capacity_0"],
        1: params["capacity_1"],
        2: params["capacity_2"],
    }
    demand = {
        0: params["demand_0"],
        1: params["demand_1"],
        2: params["demand_2"],
        3: params["demand_3"],
    }
    cost = {
        (0, 0): params["cost_0_0"],
        (0, 1): params["cost_0_1"],
        (0, 2): params["cost_0_2"],
        (0, 3): params["cost_0_3"],
        (1, 0): params["cost_1_0"],
        (1, 1): params["cost_1_1"],
        (1, 2): params["cost_1_2"],
        (1, 3): params["cost_1_3"],
        (2, 0): params["cost_2_0"],
        (2, 1): params["cost_2_1"],
        (2, 2): params["cost_2_2"],
        (2, 3): params["cost_2_3"],
    }
    min_delivery = {
        0: params["min_delivery_0"],
        1: params["min_delivery_1"],
        2: params["min_delivery_2"],
    }
    min_producers = params["min_producers_per_contract"]

    model.x = pyo.Var(producers, contracts, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(producers, contracts, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost[i, j] * mdl.x[i, j] for i in producers for j in contracts)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def capacity_rule(mdl, i):
        return sum(mdl.x[i, j] for j in contracts) <= capacity[i]
    model.capacity_con = pyo.Constraint(producers, rule=capacity_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in producers) >= demand[j]
    model.demand_con = pyo.Constraint(contracts, rule=demand_rule)

    def upper_link_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i] * mdl.y[i, j]
    model.upper_link = pyo.Constraint(producers, contracts, rule=upper_link_rule)

    def lower_link_rule(mdl, i, j):
        return mdl.x[i, j] >= min_delivery[i] * mdl.y[i, j]
    model.lower_link = pyo.Constraint(producers, contracts, rule=lower_link_rule)

    def min_producers_rule(mdl, j):
        return sum(mdl.y[i, j] for i in producers) >= min_producers
    model.min_producers_con = pyo.Constraint(contracts, rule=min_producers_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "solve failed"}
    return {"objective": obj_val, "status": "optimal"}