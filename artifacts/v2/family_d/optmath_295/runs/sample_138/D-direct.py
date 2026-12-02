import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply_demand = params["supply_demand"]
    costs = params["costs"]
    capacities = params["capacities"]
    n = 6
    I = range(n)
    arcs = [(i, j) for i in I for j in I if i != j]
    cost = {}
    cap = {}
    for i in I:
        dests = [j for j in I if j != i]
        for k, j in enumerate(dests):
            cost[(i, j)] = costs[i][k]
            cap[(i, j)] = capacities[i][k]
    model = pyo.ConcreteModel()
    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(cost[i, j] * model.flow[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )
    def balance_rule(mod, k):
        inflow = sum(mod.flow[i, k] for i in I if i != k)
        outflow = sum(mod.flow[k, j] for j in I if j != k)
        return inflow - outflow == supply_demand[k]
    model.balance = pyo.Constraint(I, rule=balance_rule)
    def capacity_rule(mod, i, j):
        return mod.flow[i, j] <= cap[i, j]
    model.capacity = pyo.Constraint(arcs, rule=capacity_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}