import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    transport_cost = params["transport_cost"]
    shipping_capacity = params["shipping_capacity"]

    n_warehouses = len(supply)
    n_stores = len(demand)
    n_products = len(supply[0])

    model = pyo.ConcreteModel()

    model.I = pyo.RangeSet(0, n_warehouses - 1)
    model.J = pyo.RangeSet(0, n_stores - 1)
    model.P = pyo.RangeSet(0, n_products - 1)

    model.x = pyo.Var(model.I, model.J, model.P, domain=pyo.NonNegativeReals)

    def supply_rule(m, i, p):
        return sum(m.x[i, j, p] for j in m.J) <= supply[i][p]

    model.supply_con = pyo.Constraint(model.I, model.P, rule=supply_rule)

    def demand_rule(m, j, p):
        return sum(m.x[i, j, p] for i in m.I) >= demand[j][p]

    model.demand_con = pyo.Constraint(model.J, model.P, rule=demand_rule)

    def capacity_rule(m, i, j):
        return sum(m.x[i, j, p] for p in m.P) <= shipping_capacity[i][j]

    model.capacity_con = pyo.Constraint(model.I, model.J, rule=capacity_rule)

    def obj_rule(m):
        return sum(
            transport_cost[i][j][p] * m.x[i, j, p]
            for i in m.I
            for j in m.J
            for p in m.P
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}