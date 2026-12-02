import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    model = pyo.ConcreteModel()
    W = range(len(supply))
    D = range(len(demand))

    model.x = pyo.Var(W, D, domain=pyo.NonNegativeReals)

    def supply_rule(m, w):
        return sum(m.x[w, d] for d in D) == supply[w]
    model.supply_con = pyo.Constraint(W, rule=supply_rule)

    def demand_rule(m, d):
        return sum(m.x[w, d] for w in W) == demand[d]
    model.demand_con = pyo.Constraint(D, rule=demand_rule)

    def cap_rule(m, w, d):
        return m.x[w, d] <= capacity[w][d]
    model.cap_con = pyo.Constraint(W, D, rule=cap_rule)

    def obj_rule(m):
        return sum(cost[w][d] * m.x[w, d] for w in W for d in D)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}