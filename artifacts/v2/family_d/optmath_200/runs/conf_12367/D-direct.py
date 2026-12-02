import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    cities = [0, 1, 2, 3]
    products = [0, 1]
    arcs = [(i, j) for i in cities for j in cities if i != j]
    pairs = [(i, j) for i in cities for j in cities if i < j]

    cost = params["transport_cost_per_unit"]
    total_cap = params["total_shipping_capacity_any_pair"]
    cap_p0_01 = params["capacity_product0_city0_city1"]
    cap_p1_01 = params["capacity_product1_city0_city1"]
    cap_p0_23 = params["capacity_product0_city2_city3"]
    cap_p1_23 = params["capacity_product1_city2_city3"]

    net = {
        (0, 0): params["net_supply_product0_city0"],
        (1, 0): params["net_supply_product1_city0"],
        (0, 1): params["net_supply_product0_city1"],
        (1, 1): params["net_supply_product1_city1"],
        (0, 2): params["net_supply_product0_city2"],
        (1, 2): params["net_supply_product1_city2"],
        (0, 3): params["net_supply_product0_city3"],
        (1, 3): params["net_supply_product1_city3"],
    }

    model.flow = pyo.Var(products, arcs, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return cost * sum(mdl.flow[p, (i, j)] for p in products for (i, j) in arcs)

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(mdl, p, i):
        outflow = sum(mdl.flow[p, (i, j)] for j in cities if j != i)
        inflow = sum(mdl.flow[p, (j, i)] for j in cities if j != i)
        return outflow - inflow == net[p, i]

    model.balance = pyo.Constraint(products, cities, rule=balance_rule)

    def total_cap_rule(mdl, i, j):
        shipped = sum(mdl.flow[p, (i, j)] + mdl.flow[p, (j, i)] for p in products)
        return shipped <= total_cap

    model.total_capacity = pyo.Constraint(pairs, rule=total_cap_rule)

    model.cap_prod0_c0c1 = pyo.Constraint(
        expr=model.flow[0, (0, 1)] + model.flow[0, (1, 0)] <= cap_p0_01
    )
    model.cap_prod1_c0c1 = pyo.Constraint(
        expr=model.flow[1, (0, 1)] + model.flow[1, (1, 0)] <= cap_p1_01
    )
    model.cap_prod0_c2c3 = pyo.Constraint(
        expr=model.flow[0, (2, 3)] + model.flow[0, (3, 2)] <= cap_p0_23
    )
    model.cap_prod1_c2c3 = pyo.Constraint(
        expr=model.flow[1, (2, 3)] + model.flow[1, (3, 2)] <= cap_p1_23
    )

    try:
        Highs().solve(model)
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}