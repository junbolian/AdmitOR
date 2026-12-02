import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]
    origins = range(len(supply))
    dests = range(len(demand))
    model = pyo.ConcreteModel()
    model.x = pyo.Var(origins, dests, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i):
        return sum(mod.x[i, j] for j in dests) == supply[i]
    model.supply_con = pyo.Constraint(origins, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in origins) == demand[j]
    model.demand_con = pyo.Constraint(dests, rule=demand_rule)

    def cap_rule(mod, i, j):
        return mod.x[i, j] <= capacity[i][j]
    model.cap_con = pyo.Constraint(origins, dests, rule=cap_rule)

    def obj_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for i in origins for j in dests)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}