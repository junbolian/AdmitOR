import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4, 5, 6]
    b = {0: params["supply_node_0"], 6: -params["demand_node_6"]}
    for k in range(1, 6):
        b[k] = 0
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    cost = {(i, j): params[f"cost_{i}_{j}"] for (i, j) in arcs}
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(cost[i, j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    def balance_rule(mod, k):
        outflow = sum(mod.x[k, j] for j in nodes if j != k)
        inflow = sum(mod.x[i, k] for i in nodes if i != k)
        return outflow - inflow == b[k]

    model.balance = pyo.Constraint(nodes, rule=balance_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}