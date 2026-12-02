import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["warehouse_supply"]
    demand = params["store_demand"]
    cost = params["shipping_cost"]
    cap = params["route_capacity"]
    origins = range(len(supply))
    destinations = range(len(demand))
    model = pyo.ConcreteModel()
    model.ship = pyo.Var(origins, destinations, domain=pyo.NonNegativeReals)

    def total_cost(mdl):
        return sum(cost[i][j] * mdl.ship[i, j] for i in origins for j in destinations)

    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def supply_balance(mdl, i):
        return sum(mdl.ship[i, j] for j in destinations) == supply[i]

    model.supply_bal = pyo.Constraint(origins, rule=supply_balance)

    def demand_balance(mdl, j):
        return sum(mdl.ship[i, j] for i in origins) == demand[j]

    model.demand_bal = pyo.Constraint(destinations, rule=demand_balance)

    def route_limit(mdl, i, j):
        return mdl.ship[i, j] <= cap[i][j]

    model.route_lim = pyo.Constraint(origins, destinations, rule=route_limit)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "failed"}