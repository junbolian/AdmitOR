import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    demand = params["demand"]
    min_delivery = params["min_delivery"]
    cost = params["cost"]
    n_prod = len(capacity)
    n_cont = len(demand)
    prods = range(n_prod)
    conts = range(n_cont)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(prods, conts, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(prods, conts, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(cost[p][c] * model.x[p, c] for p in prods for c in conts),
        sense=pyo.minimize,
    )

    model.capacity_con = pyo.ConstraintList()
    for p in prods:
        model.capacity_con.add(sum(model.x[p, c] for c in conts) <= capacity[p])

    model.demand_con = pyo.ConstraintList()
    for c in conts:
        model.demand_con.add(sum(model.x[p, c] for p in prods) >= demand[c])

    model.min_del_con = pyo.ConstraintList()
    model.link_con = pyo.ConstraintList()
    for p in prods:
        for c in conts:
            model.min_del_con.add(model.x[p, c] >= min_delivery[p] * model.y[p, c])
            model.link_con.add(model.x[p, c] <= capacity[p] * model.y[p, c])

    model.atleast_con = pyo.ConstraintList()
    for c in conts:
        model.atleast_con.add(sum(model.y[p, c] for p in prods) >= 2)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}