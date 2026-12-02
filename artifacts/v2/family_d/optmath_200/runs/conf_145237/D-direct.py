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

    def supply_rule(mdl, i):
        return pyo.quicksum(mdl.x[i, j] for j in dests) == supply[i]
    model.supply_con = pyo.Constraint(origins, rule=supply_rule)

    def demand_rule(mdl, j):
        return pyo.quicksum(mdl.x[i, j] for i in origins) == demand[j]
    model.demand_con = pyo.Constraint(dests, rule=demand_rule)

    def cap_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i][j]
    model.cap_con = pyo.Constraint(origins, dests, rule=cap_rule)

    def obj_rule(mdl):
        return pyo.quicksum(cost[i][j] * mdl.x[i, j] for i in origins for j in dests)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or solver failed"}
    return {"objective": obj_val, "status": "optimal"}