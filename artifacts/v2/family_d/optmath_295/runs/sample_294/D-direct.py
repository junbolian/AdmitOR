import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    n_orig = len(supply)
    n_dest = len(demand)
    origins = range(n_orig)
    destinations = range(n_dest)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(origins, destinations, domain=pyo.NonNegativeReals)

    def supply_rule(m, i):
        return sum(m.x[i, j] for j in destinations) == supply[i]
    model.supply_con = pyo.Constraint(origins, rule=supply_rule)

    def demand_rule(m, j):
        return sum(m.x[i, j] for i in origins) == demand[j]
    model.demand_con = pyo.Constraint(destinations, rule=demand_rule)

    def obj_rule(m):
        return sum(cost[i][j] * m.x[i, j] for i in origins for j in destinations)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}