import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    nw = len(supply)
    ns = len(demand)
    W = range(nw)
    S = range(ns)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(W, S, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i):
        return sum(mod.x[i, j] for j in S) == supply[i]
    model.supply_con = pyo.Constraint(W, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in W) == demand[j]
    model.demand_con = pyo.Constraint(S, rule=demand_rule)

    def cap_rule(mod, i, j):
        return mod.x[i, j] <= capacity[i][j]
    model.cap_con = pyo.Constraint(W, S, rule=cap_rule)

    def obj_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for i in W for j in S)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}