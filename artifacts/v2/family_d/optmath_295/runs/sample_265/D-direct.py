import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = range(8)
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    cost = {(i, j): params[f"arc_cost_{i}_{j}"] for i, j in arcs}
    balance_rhs = {k: 0 for k in nodes}
    balance_rhs[0] = params["supply_node_0"]
    balance_rhs[7] = -params["demand_node_7"]
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(cost[i, j] * model.x[i, j] for i, j in arcs),
        sense=pyo.minimize,
    )

    def balance_rule(m, k):
        outflow = sum(m.x[k, j] for j in nodes if j != k)
        inflow = sum(m.x[i, k] for i in nodes if i != k)
        return outflow - inflow == balance_rhs[k]

    model.balance = pyo.Constraint(nodes, rule=balance_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}