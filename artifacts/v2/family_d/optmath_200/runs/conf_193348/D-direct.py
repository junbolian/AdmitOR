import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    producer_capacity = params["producer_capacity"]
    contract_demand = params["contract_demand"]
    contract_min_producers = params["contract_min_producers"]
    producer_min_delivery = params["producer_min_delivery"]
    raw_cost = params["cost"]

    n_prod = 4
    n_cont = 6

    if isinstance(raw_cost[0], (list, tuple)):
        cost = raw_cost
    else:
        cost = [[raw_cost[p * n_cont + c] for c in range(n_cont)] for p in range(n_prod)]

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, n_prod - 1)
    model.C = pyo.RangeSet(0, n_cont - 1)

    model.x = pyo.Var(model.P, model.C, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.P, model.C, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost[p][c] * mdl.x[p, c] for p in mdl.P for c in mdl.C)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mdl, p):
        return sum(mdl.x[p, c] for c in mdl.C) <= producer_capacity[p]
    model.cap_con = pyo.Constraint(model.P, rule=cap_rule)

    def dem_rule(mdl, c):
        return sum(mdl.x[p, c] for p in mdl.P) >= contract_demand[c]
    model.dem_con = pyo.Constraint(model.C, rule=dem_rule)

    def nprod_rule(mdl, c):
        return sum(mdl.y[p, c] for p in mdl.P) >= contract_min_producers[c]
    model.nprod_con = pyo.Constraint(model.C, rule=nprod_rule)

    def min_del_rule(mdl, p, c):
        return mdl.x[p, c] >= producer_min_delivery[p] * mdl.y[p, c]
    model.min_del_con = pyo.Constraint(model.P, model.C, rule=min_del_rule)

    def link_rule(mdl, p, c):
        return mdl.x[p, c] <= producer_capacity[p] * mdl.y[p, c]
    model.link_con = pyo.Constraint(model.P, model.C, rule=link_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}