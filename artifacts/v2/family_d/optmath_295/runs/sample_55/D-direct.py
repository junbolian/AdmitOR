import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    transport_cost = params["transport_cost"]
    n_origins = 11
    n_destinations = 12
    origins = range(n_origins)
    destinations = range(n_destinations)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(origins, destinations, domain=pyo.NonNegativeReals)

    def supply_rule(m, i):
        return sum(m.x[i, j] for j in destinations) == supply[i]

    model.supply_con = pyo.Constraint(origins, rule=supply_rule)

    def demand_rule(m, j):
        return sum(m.x[i, j] for i in origins) == demand[j]

    model.demand_con = pyo.Constraint(destinations, rule=demand_rule)

    def obj_rule(m):
        return sum(transport_cost[i][j] * m.x[i, j] for i in origins for j in destinations)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}