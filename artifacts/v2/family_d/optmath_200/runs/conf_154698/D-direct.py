import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]
    n_origins = params["n_origins"]
    n_destinations = params["n_destinations"]

    model = pyo.ConcreteModel()

    model.origins = pyo.RangeSet(0, n_origins - 1)
    model.destinations = pyo.RangeSet(0, n_destinations - 1)

    model.ship = pyo.Var(model.origins, model.destinations, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i):
        return sum(mod.ship[i, j] for j in mod.destinations) == supply[i]

    model.supply_con = pyo.Constraint(model.origins, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.ship[i, j] for i in mod.origins) == demand[j]

    model.demand_con = pyo.Constraint(model.destinations, rule=demand_rule)

    def capacity_rule(mod, i, j):
        return mod.ship[i, j] <= capacity[i][j]

    model.capacity_con = pyo.Constraint(model.origins, model.destinations, rule=capacity_rule)

    def objective_rule(mod):
        return sum(cost[i][j] * mod.ship[i, j] for i in mod.origins for j in mod.destinations)

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "failed"}

    return {"objective": obj_val, "status": "optimal"}