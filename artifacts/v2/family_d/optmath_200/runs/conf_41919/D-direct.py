import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    demand = params["demand"]
    cost = params["cost"]
    min_producers = params["min_producers"]
    min_delivery = params["min_delivery"]

    n_prod = len(capacity)
    n_cont = len(demand)

    model = pyo.ConcreteModel()

    model.producers = pyo.RangeSet(0, n_prod - 1)
    model.contracts = pyo.RangeSet(0, n_cont - 1)

    model.x = pyo.Var(model.producers, model.contracts, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.producers, model.contracts, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in mdl.producers for j in mdl.contracts)
    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def capacity_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.contracts) <= capacity[i]
    model.capacity_limit = pyo.Constraint(model.producers, rule=capacity_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.producers) >= demand[j]
    model.demand_limit = pyo.Constraint(model.contracts, rule=demand_rule)

    def min_producers_rule(mdl, j):
        return sum(mdl.y[i, j] for i in mdl.producers) >= min_producers[j]
    model.min_producers_limit = pyo.Constraint(model.contracts, rule=min_producers_rule)

    def min_delivery_rule(mdl, i, j):
        return mdl.x[i, j] >= min_delivery[i] * mdl.y[i, j]
    model.min_delivery_limit = pyo.Constraint(model.producers, model.contracts, rule=min_delivery_rule)

    def link_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i] * mdl.y[i, j]
    model.link_limit = pyo.Constraint(model.producers, model.contracts, rule=link_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}