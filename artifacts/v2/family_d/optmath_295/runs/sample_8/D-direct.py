import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_cost = params["arc_cost"]
    net_outflow_node_0 = params["net_outflow_node_0"]
    net_inflow_node_7 = params["net_inflow_node_7"]

    nodes = list(range(8))
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    cost = {arcs[k]: arc_cost[k] for k in range(len(arcs))}

    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(cost[a] * model.x[a] for a in arcs),
        sense=pyo.minimize,
    )

    def balance_rule(m, n):
        outflow = sum(m.x[n, j] for j in nodes if j != n)
        inflow = sum(m.x[i, n] for i in nodes if i != n)
        if n == 0:
            return outflow - inflow == net_outflow_node_0
        if n == 7:
            return inflow - outflow == net_inflow_node_7
        return inflow - outflow == 0

    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}