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
    min_delivery = {
        0: params["min_delivery_0"],
        1: params["min_delivery_1"],
        2: params["min_delivery_2"],
    }
    cost = {(i, j): params[f"cost_{i}_{j}"] for i in producers for j in contracts}

    model.x = pyo.Var(producers, contracts, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(producers, contracts, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(cost[i, j] * model.x[i, j] for i in producers for j in contracts),
        sense=pyo.minimize,
    )

    def cap_rule(mdl, i):
        return sum(mdl.x[i, j] for j in contracts) <= capacity[i]
    model.capacity_con = pyo.Constraint(producers, rule=cap_rule)

    def dem_rule(mdl, j):
        return sum(mdl.x[i, j] for i in producers) >= demand[j]
    model.demand_con = pyo.Constraint(contracts, rule=dem_rule)

    def min_del_rule(mdl, i, j):
        return mdl.x[i, j] >= min_delivery[i] * mdl.y[i, j]
    model.min_delivery_con = pyo.Constraint(producers, contracts, rule=min_del_rule)

    def link_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i] * mdl.y[i, j]
    model.link_con = pyo.Constraint(producers, contracts, rule=link_rule)

    def min_contrib_rule(mdl, j):
        return sum(mdl.y[i, j] for i in producers) >= 2
    model.min_contrib_con = pyo.Constraint(contracts, rule=min_contrib_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}