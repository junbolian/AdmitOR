import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    transport_cost = params["transport_cost"]
    origins = range(len(supply))
    destinations = range(len(demand))
    model = pyo.ConcreteModel()
    model.x = pyo.Var(origins, destinations, domain=pyo.NonNegativeReals)

    def supply_rule(mdl, i):
        return sum(mdl.x[i, j] for j in destinations) == supply[i]
    model.supply_con = pyo.Constraint(origins, rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in origins) == demand[j]
    model.demand_con = pyo.Constraint(destinations, rule=demand_rule)

    def obj_rule(mdl):
        return sum(transport_cost[i][j] * mdl.x[i, j] for i in origins for j in destinations)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}