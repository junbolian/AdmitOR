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
    def obj_rule(m):
        return sum(cost[i][j] * m.x[i, j] for i in origins for j in dests)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def supply_rule(m, i):
        return sum(m.x[i, j] for j in dests) <= supply[i]
    model.supply_con = pyo.Constraint(origins, rule=supply_rule)
    def demand_rule(m, j):
        return sum(m.x[i, j] for i in origins) >= demand[j]
    model.demand_con = pyo.Constraint(dests, rule=demand_rule)
    def cap_rule(m, i, j):
        return m.x[i, j] <= capacity[i][j]
    model.cap_con = pyo.Constraint(origins, dests, rule=cap_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}