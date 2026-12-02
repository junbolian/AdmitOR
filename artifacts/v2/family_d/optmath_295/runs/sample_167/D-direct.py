import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    min_contributors = params["min_contributors"]
    min_delivery = params["min_delivery"]
    n_producers = params["n_producers"]
    n_contracts = params["n_contracts"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_producers - 1)
    model.J = pyo.RangeSet(0, n_contracts - 1)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for i in mod.I for j in mod.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def capacity_rule(mod, i):
        return sum(mod.x[i, j] for j in mod.J) <= capacity[i]
    model.capacity_con = pyo.Constraint(model.I, rule=capacity_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in mod.I) >= demand[j]
    model.demand_con = pyo.Constraint(model.J, rule=demand_rule)

    def contributors_rule(mod, j):
        return sum(mod.y[i, j] for i in mod.I) >= min_contributors[j]
    model.contributors_con = pyo.Constraint(model.J, rule=contributors_rule)

    def min_delivery_rule(mod, i, j):
        return mod.x[i, j] >= min_delivery[i] * mod.y[i, j]
    model.min_delivery_con = pyo.Constraint(model.I, model.J, rule=min_delivery_rule)

    def link_rule(mod, i, j):
        return mod.x[i, j] <= capacity[i] * mod.y[i, j]
    model.link_con = pyo.Constraint(model.I, model.J, rule=link_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}