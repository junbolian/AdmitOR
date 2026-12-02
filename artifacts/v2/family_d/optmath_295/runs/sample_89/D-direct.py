import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    num_origins = params["num_origins"]
    num_destinations = params["num_destinations"]

    model = pyo.ConcreteModel()
    model.origins = pyo.RangeSet(0, num_origins - 1)
    model.destinations = pyo.RangeSet(0, num_destinations - 1)

    model.x = pyo.Var(model.origins, model.destinations, domain=pyo.NonNegativeReals)

    def supply_rule(model, i):
        return sum(model.x[i, j] for j in model.destinations) <= supply[i]

    model.supply_con = pyo.Constraint(model.origins, rule=supply_rule)

    def demand_rule(model, j):
        return sum(model.x[i, j] for i in model.origins) == demand[j]

    model.demand_con = pyo.Constraint(model.destinations, rule=demand_rule)

    def obj_rule(model):
        return sum(cost[i][j] * model.x[i, j] for i in model.origins for j in model.destinations)

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}