import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    warehouse_supply = params["warehouse_supply"]
    store_demand = params["store_demand"]
    transport_cost = params["transport_cost"]
    route_capacity = params["route_capacity"]

    warehouses = range(len(warehouse_supply))
    stores = range(len(store_demand))

    model = pyo.ConcreteModel()
    model.ship = pyo.Var(warehouses, stores, domain=pyo.NonNegativeReals)

    def supply_rule(mdl, i):
        return sum(mdl.ship[i, j] for j in stores) <= warehouse_supply[i]
    model.supply_limit = pyo.Constraint(warehouses, rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.ship[i, j] for i in warehouses) == store_demand[j]
    model.demand_meet = pyo.Constraint(stores, rule=demand_rule)

    def cap_rule(mdl, i, j):
        return mdl.ship[i, j] <= route_capacity[i][j]
    model.route_limit = pyo.Constraint(warehouses, stores, rule=cap_rule)

    def cost_rule(mdl):
        return sum(transport_cost[i][j] * mdl.ship[i, j] for i in warehouses for j in stores)
    model.total_cost = pyo.Objective(rule=cost_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
    except (ValueError, TypeError):
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}