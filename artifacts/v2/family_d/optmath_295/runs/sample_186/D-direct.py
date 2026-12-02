import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    demand = params["demand"]
    min_delivery = params["min_delivery"]
    cost = params["cost"]
    min_producers = params["min_producers"]

    n_prod = len(capacity)
    n_cont = len(demand)
    producers = range(n_prod)
    contracts = range(n_cont)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(producers, contracts, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(producers, contracts, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in producers for j in contracts)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mdl, i):
        return sum(mdl.x[i, j] for j in contracts) <= capacity[i]
    model.cap_con = pyo.Constraint(producers, rule=cap_rule)

    def dem_rule(mdl, j):
        return sum(mdl.x[i, j] for i in producers) >= demand[j]
    model.dem_con = pyo.Constraint(contracts, rule=dem_rule)

    def num_rule(mdl, j):
        return sum(mdl.y[i, j] for i in producers) >= min_producers[j]
    model.num_con = pyo.Constraint(contracts, rule=num_rule)

    def min_del_rule(mdl, i, j):
        return mdl.x[i, j] >= min_delivery[i] * mdl.y[i, j]
    model.min_del_con = pyo.Constraint(producers, contracts, rule=min_del_rule)

    def link_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i] * mdl.y[i, j]
    model.link_con = pyo.Constraint(producers, contracts, rule=link_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}