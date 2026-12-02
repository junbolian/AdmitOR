import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    transport_cost = params["transport_cost"]
    node_net_demand = params["node_net_demand"]
    node_capacity = params["node_capacity"]
    link_capacity = params["link_capacity"]

    nodes = list(range(7))
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    cost = {arcs[k]: transport_cost[k] for k in range(len(arcs))}
    lcap = {arcs[k]: link_capacity[k] for k in range(len(arcs))}

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    model.total_cost = pyo.Objective(
        expr=sum(cost[a] * model.flow[a] for a in arcs),
        sense=pyo.minimize,
    )

    def balance_rule(m, k):
        inflow = sum(m.flow[i, k] for i in nodes if i != k)
        outflow = sum(m.flow[k, j] for j in nodes if j != k)
        return inflow - outflow == node_net_demand[k]

    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    def receive_rule(m, k):
        return sum(m.flow[i, k] for i in nodes if i != k) <= node_capacity[k]

    model.receive_limit = pyo.Constraint(nodes, rule=receive_rule)

    def link_rule(m, i, j):
        return m.flow[i, j] <= lcap[i, j]

    model.link_limit = pyo.Constraint(arcs, rule=link_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}