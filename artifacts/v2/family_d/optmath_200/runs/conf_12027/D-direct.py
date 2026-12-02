import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    demand = params["demand"]
    min_producers = params["min_producers"]
    min_delivery = params["min_delivery"]
    cost = params["cost"]

    I = range(len(capacity))
    J = range(len(demand))

    model = pyo.ConcreteModel()

    model.x = pyo.Var(I, J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(I, J, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in I for j in J)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mdl, i):
        return sum(mdl.x[i, j] for j in J) <= capacity[i]

    model.capacity_con = pyo.Constraint(I, rule=cap_rule)

    def dem_rule(mdl, j):
        return sum(mdl.x[i, j] for i in I) >= demand[j]

    model.demand_con = pyo.Constraint(J, rule=dem_rule)

    def minprod_rule(mdl, j):
        return sum(mdl.y[i, j] for i in I) >= min_producers[j]

    model.minprod_con = pyo.Constraint(J, rule=minprod_rule)

    def min_del_rule(mdl, i, j):
        return mdl.x[i, j] >= min_delivery[i] * mdl.y[i, j]

    model.min_del_con = pyo.Constraint(I, J, rule=min_del_rule)

    def max_del_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i] * mdl.y[i, j]

    model.max_del_con = pyo.Constraint(I, J, rule=max_del_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}