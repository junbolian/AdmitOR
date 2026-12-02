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
    model.flow = pyo.Var(origins, dests, domain=pyo.NonNegativeReals)

    def total_cost(mdl):
        return sum(cost[i][j] * mdl.flow[i, j] for i in origins for j in dests)
    model.objective = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def supply_limit(mdl, i):
        return sum(mdl.flow[i, j] for j in dests) == supply[i]
    model.supply_con = pyo.Constraint(origins, rule=supply_limit)

    def demand_limit(mdl, j):
        return sum(mdl.flow[i, j] for i in origins) == demand[j]
    model.demand_con = pyo.Constraint(dests, rule=demand_limit)

    def capacity_limit(mdl, i, j):
        return mdl.flow[i, j] <= capacity[i][j]
    model.capacity_con = pyo.Constraint(origins, dests, rule=capacity_limit)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}