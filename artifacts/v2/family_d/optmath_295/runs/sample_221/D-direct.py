import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4, 5, 6, 7]
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    cost = {(i, j): params[f"edge_cost_{i}_{j}"] for i, j in arcs}
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(cost[a] * model.x[a] for a in arcs),
        sense=pyo.minimize,
    )
    supply0 = params["net_supply_node_0"]
    demand7 = params["net_demand_node_7"]
    bal = params["flow_balance_intermediate"]

    def balance(m, n):
        out_flow = sum(m.x[n, j] for j in nodes if j != n)
        in_flow = sum(m.x[i, n] for i in nodes if i != n)
        if n == 0:
            return out_flow - in_flow == supply0
        if n == 7:
            return in_flow - out_flow == demand7
        return in_flow - out_flow == bal

    model.balance = pyo.Constraint(nodes, rule=balance)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}