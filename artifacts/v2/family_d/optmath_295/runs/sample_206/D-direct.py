import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    transport_cost = params["transport_cost"]
    transport_limit = params["transport_limit"]

    origins = range(len(supply))
    destinations = range(len(demand))

    model = pyo.ConcreteModel()

    model.flow = pyo.Var(origins, destinations, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i):
        return sum(mod.flow[i, j] for j in destinations) == supply[i]
    model.supply_con = pyo.Constraint(origins, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.flow[i, j] for i in origins) == demand[j]
    model.demand_con = pyo.Constraint(destinations, rule=demand_rule)

    def limit_rule(mod, i, j):
        return mod.flow[i, j] <= transport_limit[i][j]
    model.limit_con = pyo.Constraint(origins, destinations, rule=limit_rule)

    def obj_rule(mod):
        return sum(transport_cost[i][j] * mod.flow[i, j] for i in origins for j in destinations)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}