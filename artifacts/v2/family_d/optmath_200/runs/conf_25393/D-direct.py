import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = range(8)
    arcs = [(i, j) for i in cities for j in cities if i != j]
    model.arcs = pyo.Set(initialize=arcs, dimen=2)

    cost = {(i, j): params[f"cost_{i}_to_{j}"] for i, j in arcs}
    cap = {(i, j): params[f"cap_{i}_to_{j}"] for i, j in arcs}
    demand = params["net_demand"]

    model.flow = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i, j):
        return mdl.flow[i, j] <= cap[i, j]
    model.capacity = pyo.Constraint(model.arcs, rule=cap_rule)

    def bal_rule(mdl, i):
        inflow = sum(mdl.flow[j, i] for j in cities if j != i)
        outflow = sum(mdl.flow[i, j] for j in cities if j != i)
        return inflow - outflow == demand[i]
    model.balance = pyo.Constraint(cities, rule=bal_rule)

    model.objective = pyo.Objective(
        expr=sum(cost[i, j] * model.flow[i, j] for i, j in arcs),
        sense=pyo.minimize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}