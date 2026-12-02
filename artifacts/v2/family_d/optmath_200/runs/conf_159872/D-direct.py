import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    origins = range(len(supply))
    dests = range(len(demand))
    products = range(len(supply[0]))

    model = pyo.ConcreteModel()

    model.x = pyo.Var(origins, dests, products, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(cost[i][j][k] * mod.x[i, j, k]
                   for i in origins for j in dests for k in products)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def supply_rule(mod, i, k):
        return sum(mod.x[i, j, k] for j in dests) == supply[i][k]

    model.supply_con = pyo.Constraint(origins, products, rule=supply_rule)

    def demand_rule(mod, j, k):
        return sum(mod.x[i, j, k] for i in origins) == demand[j][k]

    model.demand_con = pyo.Constraint(dests, products, rule=demand_rule)

    def cap_rule(mod, i, j):
        return sum(mod.x[i, j, k] for k in products) <= capacity[i][j]

    model.cap_con = pyo.Constraint(origins, dests, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}