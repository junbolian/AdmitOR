import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply_demand = params["supply_demand"]
    cost_flat = params["cost_matrix"]
    cap_flat = params["capacity_matrix"]
    n = 6
    cities = range(n)
    arcs = []
    cost = {}
    capacity = {}
    k = 0
    for i in cities:
        for j in cities:
            if i != j:
                arcs.append((i, j))
                cost[(i, j)] = cost_flat[k]
                capacity[(i, j)] = cap_flat[k]
                k += 1
    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=arcs, dimen=2)
    model.flow = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)
    def cap_rule(mdl, i, j):
        return mdl.flow[i, j] <= capacity[(i, j)]
    model.capacity_limit = pyo.Constraint(model.arcs, rule=cap_rule)
    def balance_rule(mdl, i):
        outflow = sum(mdl.flow[i, j] for j in cities if j != i)
        inflow = sum(mdl.flow[j, i] for j in cities if j != i)
        return outflow - inflow == supply_demand[i]
    model.balance = pyo.Constraint(cities, rule=balance_rule)
    model.objective = pyo.Objective(
        expr=sum(cost[(i, j)] * model.flow[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}