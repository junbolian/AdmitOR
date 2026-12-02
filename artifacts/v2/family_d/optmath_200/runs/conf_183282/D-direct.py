import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    transport_capacity = params["transport_capacity"]

    origins = range(4)
    destinations = range(5)
    products = range(2)

    model = pyo.ConcreteModel()
    model.ship = pyo.Var(origins, destinations, products, domain=pyo.NonNegativeReals)

    def objective_rule(mod):
        return sum(
            cost[i][j][p] * mod.ship[i, j, p]
            for i in origins
            for j in destinations
            for p in products
        )

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def supply_rule(mod, i, p):
        return sum(mod.ship[i, j, p] for j in destinations) == supply[i][p]

    model.supply_limit = pyo.Constraint(origins, products, rule=supply_rule)

    def demand_rule(mod, j, p):
        return sum(mod.ship[i, j, p] for i in origins) == demand[j][p]

    model.demand_req = pyo.Constraint(destinations, products, rule=demand_rule)

    def capacity_rule(mod, i, j):
        return sum(mod.ship[i, j, p] for p in products) <= transport_capacity[i][j]

    model.link_capacity = pyo.Constraint(origins, destinations, rule=capacity_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}