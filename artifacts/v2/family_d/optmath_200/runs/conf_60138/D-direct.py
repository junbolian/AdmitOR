import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    min_contributors = params["min_contributors"]
    min_delivery = params["min_delivery"]

    P = range(len(capacity))
    C = range(len(demand))

    model = pyo.ConcreteModel()
    model.x = pyo.Var(P, C, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(P, C, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(cost[p][c] * model.x[p, c] for p in P for c in C),
        sense=pyo.minimize,
    )

    model.producer_capacity = pyo.ConstraintList()
    for p in P:
        model.producer_capacity.add(sum(model.x[p, c] for c in C) <= capacity[p])

    model.contract_demand = pyo.ConstraintList()
    for c in C:
        model.contract_demand.add(sum(model.x[p, c] for p in P) >= demand[c])

    model.min_producers = pyo.ConstraintList()
    for c in C:
        model.min_producers.add(sum(model.y[p, c] for p in P) >= min_contributors[c])

    model.min_energy = pyo.ConstraintList()
    for p in P:
        for c in C:
            model.min_energy.add(model.x[p, c] >= min_delivery[p] * model.y[p, c])

    model.link_upper = pyo.ConstraintList()
    for p in P:
        for c in C:
            model.link_upper.add(model.x[p, c] <= capacity[p] * model.y[p, c])

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}