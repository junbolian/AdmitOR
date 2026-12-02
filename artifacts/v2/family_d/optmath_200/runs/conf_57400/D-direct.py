import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = [0, 1, 2]
    products = [0, 1]
    arcs = [(i, j) for i in cities for j in cities if i != j]
    model.ARCS = pyo.Set(initialize=arcs, dimen=2)
    model.ship = pyo.Var(model.ARCS, products, domain=pyo.NonNegativeReals)

    shipping_cost = params["shipping_cost"]

    def obj_rule(m):
        return shipping_cost * sum(m.ship[i, j, p] for (i, j) in arcs for p in products)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    net = {}
    net[0, 0] = params["net_demand_prod0_city0"]
    net[0, 1] = -params["net_supply_prod1_city0"]
    net[1, 0] = params["net_demand_prod0_city1"]
    net[1, 1] = params["net_demand_prod1_city1"]
    net[2, 0] = -params["net_supply_prod0_city2"]
    net[2, 1] = params["net_demand_prod1_city2"]

    def balance_rule(m, c, p):
        inflow = sum(m.ship[i, c, p] for i in cities if i != c)
        outflow = sum(m.ship[c, j, p] for j in cities if j != c)
        return inflow - outflow == net[c, p]

    model.balance = pyo.Constraint(cities, products, rule=balance_rule)

    joint_cap = params["joint_capacity"]

    def joint_rule(m, i, j):
        return sum(m.ship[i, j, p] for p in products) <= joint_cap

    model.joint_cap_con = pyo.Constraint(model.ARCS, rule=joint_rule)

    cap = {}
    cap[0, 1, 0] = params["prod_cap_01_p0"]
    cap[0, 1, 1] = params["prod_cap_01_p1"]
    cap[0, 2, 0] = params["prod_cap_02_p0"]
    cap[0, 2, 1] = params["prod_cap_02_p1"]
    cap[1, 0, 0] = params["prod_cap_10_p0"]
    cap[1, 0, 1] = params["prod_cap_10_p1"]
    cap[1, 2, 0] = params["prod_cap_12_p0"]
    cap[1, 2, 1] = params["prod_cap_12_p1"]
    cap[2, 0, 0] = params["prod_cap_20_p0"]
    cap[2, 0, 1] = params["prod_cap_20_p1"]
    cap[2, 1, 0] = params["prod_cap_21_p0"]
    cap[2, 1, 1] = params["prod_cap_21_p1"]

    def prodcap_rule(m, i, j, p):
        return m.ship[i, j, p] <= cap[i, j, p]

    model.prod_cap_con = pyo.Constraint(model.ARCS, products, rule=prodcap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}