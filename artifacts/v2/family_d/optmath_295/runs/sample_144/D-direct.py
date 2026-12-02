import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    transport_cost = params["transport_cost"]

    warehouses = range(len(supply))
    stores = range(len(demand))

    model = pyo.ConcreteModel()

    model.ship = pyo.Var(warehouses, stores, domain=pyo.NonNegativeReals)

    model.total_cost = pyo.Objective(
        expr=sum(
            transport_cost[i][j] * model.ship[i, j]
            for i in warehouses
            for j in stores
        ),
        sense=pyo.minimize,
    )

    def supply_rule(mod, i):
        return sum(mod.ship[i, j] for j in stores) == supply[i]

    model.supply_con = pyo.Constraint(warehouses, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.ship[i, j] for i in warehouses) == demand[j]

    model.demand_con = pyo.Constraint(stores, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}