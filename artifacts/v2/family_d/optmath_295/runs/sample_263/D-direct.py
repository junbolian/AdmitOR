import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]
    n_orig = params["num_origins"]
    n_dest = params["num_destinations"]

    model = pyo.ConcreteModel()
    model.origins = pyo.RangeSet(0, n_orig - 1)
    model.dests = pyo.RangeSet(0, n_dest - 1)
    model.flow = pyo.Var(model.origins, model.dests, domain=pyo.NonNegativeReals)

    def supply_rule(mdl, i):
        return sum(mdl.flow[i, j] for j in mdl.dests) == supply[i]
    model.supply_limit = pyo.Constraint(model.origins, rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.flow[i, j] for i in mdl.origins) == demand[j]
    model.demand_req = pyo.Constraint(model.dests, rule=demand_rule)

    def capacity_rule(mdl, i, j):
        return mdl.flow[i, j] <= capacity[i][j]
    model.trans_cap = pyo.Constraint(model.origins, model.dests, rule=capacity_rule)

    def total_cost(mdl):
        return sum(cost[i][j] * mdl.flow[i, j] for i in mdl.origins for j in mdl.dests)
    model.total_cost = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}