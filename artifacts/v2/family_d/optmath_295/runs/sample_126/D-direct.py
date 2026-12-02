import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    min_contributors = params["min_contributors"]
    min_delivery = params["min_delivery"]

    producers = range(5)
    contracts = range(7)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(producers, contracts, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(producers, contracts, domain=pyo.Binary)

    def obj_rule(m):
        return sum(cost[i][j] * m.x[i, j] for i in producers for j in contracts)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(m, i):
        return sum(m.x[i, j] for j in contracts) <= capacity[i]
    model.capacity_con = pyo.Constraint(producers, rule=cap_rule)

    def dem_rule(m, j):
        return sum(m.x[i, j] for i in producers) >= demand[j]
    model.demand_con = pyo.Constraint(contracts, rule=dem_rule)

    def contrib_rule(m, j):
        return sum(m.y[i, j] for i in producers) >= min_contributors[j]
    model.min_contrib_con = pyo.Constraint(contracts, rule=contrib_rule)

    def lower_link_rule(m, i, j):
        return m.x[i, j] >= min_delivery[i] * m.y[i, j]
    model.lower_link_con = pyo.Constraint(producers, contracts, rule=lower_link_rule)

    def upper_link_rule(m, i, j):
        return m.x[i, j] <= capacity[i] * m.y[i, j]
    model.upper_link_con = pyo.Constraint(producers, contracts, rule=upper_link_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}