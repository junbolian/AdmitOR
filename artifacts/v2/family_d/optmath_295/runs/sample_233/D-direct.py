import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    min_producers = params["min_producers"]
    min_delivery = params["min_delivery"]

    producers = range(4)
    contracts = range(5)

    model = pyo.ConcreteModel()

    model.x = pyo.Var(producers, contracts, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(producers, contracts, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for i in producers for j in contracts)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def capacity_rule(mod, i):
        return sum(mod.x[i, j] for j in contracts) <= capacity[i]
    model.capacity_con = pyo.Constraint(producers, rule=capacity_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in producers) >= demand[j]
    model.demand_con = pyo.Constraint(contracts, rule=demand_rule)

    def min_prod_rule(mod, j):
        return sum(mod.y[i, j] for i in producers) >= min_producers[j]
    model.min_prod_con = pyo.Constraint(contracts, rule=min_prod_rule)

    def min_del_rule(mod, i, j):
        return mod.x[i, j] >= min_delivery[i] * mod.y[i, j]
    model.min_del_con = pyo.Constraint(producers, contracts, rule=min_del_rule)

    def link_rule(mod, i, j):
        return mod.x[i, j] <= capacity[i] * mod.y[i, j]
    model.link_con = pyo.Constraint(producers, contracts, rule=link_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}