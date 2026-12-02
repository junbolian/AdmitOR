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
    model.ship = pyo.Var(model.origins, model.destinations, domain=pyo.NonNegativeReals)

    def supply_rule(mdl, i):
        return sum(mdl.ship[i, j] for j in mdl.destinations) == supply[i]
    model.supply_con = pyo.Constraint(model.origins, rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.ship[i, j] for i in mdl.origins) == demand[j]
    model.demand_con = pyo.Constraint(model.destinations, rule=demand_rule)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.ship[i, j] for i in mdl.origins for j in mdl.destinations)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}