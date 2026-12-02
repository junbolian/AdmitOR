import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4, 5, 6]
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    cost = {(i, j): params[f"cost_{i}_{j}"] for (i, j) in arcs}
    net_out = {n: 0.0 for n in nodes}
    net_out[0] = params["supply_node_0"]
    net_out[6] = -params["demand_node_6"]
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(cost[a] * model.x[a] for a in arcs),
        sense=pyo.minimize,
    )

    def balance_rule(mod, n):
        outflow = sum(mod.x[(n, j)] for j in nodes if j != n)
        inflow = sum(mod.x[(i, n)] for i in nodes if i != n)
        return outflow - inflow == net_out[n]

    model.balance = pyo.Constraint(nodes, rule=balance_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}