import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    n_origins = len(supply)
    n_destinations = len(demand)
    n_products = len(supply[0])
    origins = range(n_origins)
    destinations = range(n_destinations)
    products = range(n_products)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(origins, destinations, products, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(
            cost[o][d][p] * mdl.x[o, d, p]
            for o in origins
            for d in destinations
            for p in products
        )

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def supply_rule(mdl, o, p):
        return sum(mdl.x[o, d, p] for d in destinations) == supply[o][p]

    model.supply_con = pyo.Constraint(origins, products, rule=supply_rule)

    def demand_rule(mdl, d, p):
        return sum(mdl.x[o, d, p] for o in origins) == demand[d][p]

    model.demand_con = pyo.Constraint(destinations, products, rule=demand_rule)

    def capacity_rule(mdl, o, d):
        return sum(mdl.x[o, d, p] for p in products) <= capacity[o][d]

    model.capacity_con = pyo.Constraint(origins, destinations, rule=capacity_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}