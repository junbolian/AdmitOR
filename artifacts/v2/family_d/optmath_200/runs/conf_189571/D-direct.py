import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    facilities = range(10)
    centers = range(12)
    supply = params["supply"]
    demand = params["demand"]
    low = params["cost_range_low"]
    high = params["cost_range_high"]
    default_c = (low + high) / 2.0
    cost = {(i, j): default_c for i in facilities for j in centers}
    cost[0, 0] = params["cost_f0_c0"]
    cost[0, 1] = params["cost_f0_c1"]
    cost[1, 0] = params["cost_f1_c0"]
    cost[2, 1] = params["cost_f2_c1"]
    model.x = pyo.Var(facilities, centers, domain=pyo.NonNegativeReals)
    def supply_rule(m, i):
        return sum(m.x[i, j] for j in centers) == supply[i]
    model.supply_con = pyo.Constraint(facilities, rule=supply_rule)
    def demand_rule(m, j):
        return sum(m.x[i, j] for i in facilities) == demand[j]
    model.demand_con = pyo.Constraint(centers, rule=demand_rule)
    def obj_rule(m):
        return sum(cost[i, j] * m.x[i, j] for i in facilities for j in centers)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}