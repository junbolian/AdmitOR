import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    net_supply = params["net_supply"]
    transport_cost = params["transport_cost"]
    node_capacity = params["node_capacity"]
    link_capacity = params["link_capacity"]

    N = 7
    cities = range(N)
    arcs = [(i, j) for i in cities for j in cities if i != j]
    arc_idx = {arc: k for k, arc in enumerate(arcs)}

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(transport_cost[arc_idx[i, j]] * m.flow[i, j] for (i, j) in arcs)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(m, i):
        outflow = sum(m.flow[i, j] for j in cities if j != i)
        inflow = sum(m.flow[j, i] for j in cities if j != i)
        return outflow - inflow == net_supply[i]

    model.balance = pyo.Constraint(cities, rule=balance_rule)

    def node_cap_rule(m, i):
        inflow = sum(m.flow[j, i] for j in cities if j != i)
        return inflow <= node_capacity[i]

    model.node_cap = pyo.Constraint(cities, rule=node_cap_rule)

    def link_cap_rule(m, i, j):
        return m.flow[i, j] <= link_capacity[arc_idx[i, j]]

    model.link_cap = pyo.Constraint(arcs, rule=link_cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}