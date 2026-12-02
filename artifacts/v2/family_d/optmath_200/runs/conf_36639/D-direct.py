import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    N = int(params["num_hubs"])
    hubs = range(N)
    edges = [(i, j) for i in hubs for j in hubs if i != j]
    model.edges = pyo.Set(initialize=edges, dimen=2)
    cost = {(i, j): params[f"cost_{i}_{j}"] for i, j in edges}
    model.x = pyo.Var(model.edges, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(cost[i, j] * mod.x[i, j] for i, j in mod.edges)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(mod, k):
        outflow = sum(mod.x[k, j] for j in hubs if j != k)
        inflow = sum(mod.x[i, k] for i in hubs if i != k)
        if k == 0:
            rhs = params["supply_hub0"]
        elif k == 10:
            rhs = -params["demand_hub10"]
        else:
            rhs = 0
        return outflow - inflow == rhs
    model.balance = pyo.Constraint(hubs, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}