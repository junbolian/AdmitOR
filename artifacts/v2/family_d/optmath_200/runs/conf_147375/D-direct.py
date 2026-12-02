import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    shipping_cost = params["shipping_cost_per_unit"]
    joint_cap = params["joint_capacity"]
    cap_0_0to1 = params["product_capacity_0_0to1"]
    cap_1_0to1 = params["product_capacity_1_0to1"]
    cap_0_1to0 = params["product_capacity_0_1to0"]
    cap_1_1to0 = params["product_capacity_1_1to0"]
    cap_generic_low = params["product_capacity_generic_low"]
    cap_generic_high = params["product_capacity_generic_high"]
    dem_c1_p0 = params["demand_city1_product0"]
    dem_c1_p1 = params["demand_city1_product1"]
    dem_c2_p0 = params["demand_city2_product0"]
    sup_c2_p1 = params["supply_city2_product1"]
    sup_c3_p0 = params["supply_city3_product0"]
    dem_c3_p1 = params["demand_city3_product1"]

    cities = [0, 1, 2, 3]
    products = [0, 1]
    cap_other = (cap_generic_low + cap_generic_high) / 2.0

    cap = {}
    for p in products:
        for i in cities:
            for j in cities:
                if i == j:
                    cap[p, i, j] = 0.0
                elif (i, j) == (0, 1):
                    cap[p, i, j] = cap_0_0to1 if p == 0 else cap_1_0to1
                elif (i, j) == (1, 0):
                    cap[p, i, j] = cap_0_1to0 if p == 0 else cap_1_1to0
                else:
                    cap[p, i, j] = cap_other

    net = {}
    net[0, 0] = 0.0
    net[0, 1] = dem_c1_p0
    net[0, 2] = dem_c2_p0
    net[0, 3] = -sup_c3_p0
    net[1, 0] = 0.0
    net[1, 1] = dem_c1_p1
    net[1, 2] = -sup_c2_p1
    net[1, 3] = dem_c3_p1

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(products, cities, cities, domain=pyo.NonNegativeReals)
    for p in products:
        for c in cities:
            model.flow[p, c, c].fix(0)

    model.balance = pyo.ConstraintList()
    for p in products:
        for c in cities:
            inflow = sum(model.flow[p, i, c] for i in cities if i != c)
            outflow = sum(model.flow[p, c, j] for j in cities if j != c)
            model.balance.add(inflow - outflow == net[p, c])

    model.joint_caps = pyo.ConstraintList()
    for i in cities:
        for j in cities:
            if i != j:
                model.joint_caps.add(model.flow[0, i, j] + model.flow[1, i, j] <= joint_cap)

    model.prod_caps = pyo.ConstraintList()
    for p in products:
        for i in cities:
            for j in cities:
                if i != j:
                    model.prod_caps.add(model.flow[p, i, j] <= cap[p, i, j])

    model.total_cost = pyo.Objective(
        expr=sum(model.flow[p, i, j] * shipping_cost
                 for p in products for i in cities for j in cities if i != j),
        sense=pyo.minimize
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}