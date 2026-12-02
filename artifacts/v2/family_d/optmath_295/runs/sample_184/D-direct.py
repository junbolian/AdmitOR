import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    origins = range(4)
    dests = range(5)
    products = range(2)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(origins, dests, products, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i, p):
        return sum(mod.x[i, j, p] for j in dests) == supply[i][p]
    model.supply_const = pyo.Constraint(origins, products, rule=supply_rule)

    def demand_rule(mod, j, p):
        return sum(mod.x[i, j, p] for i in origins) == demand[j][p]
    model.demand_const = pyo.Constraint(dests, products, rule=demand_rule)

    def capacity_rule(mod, i, j):
        return sum(mod.x[i, j, p] for p in products) <= capacity[i][j]
    model.capacity_const = pyo.Constraint(origins, dests, rule=capacity_rule)

    model.obj = pyo.Objective(
        expr=sum(cost[i][j][p] * model.x[i, j, p]
                 for i in origins for j in dests for p in products),
        sense=pyo.minimize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}