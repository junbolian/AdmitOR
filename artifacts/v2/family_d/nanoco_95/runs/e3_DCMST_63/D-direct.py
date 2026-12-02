import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    costs = params["costs"]
    max_degree = params["max_degree"]
    n = 12
    nodes = range(n)
    root = 0
    edges = [(i, j) for i in nodes for j in nodes if i < j]
    arcs = [(i, j) for i in nodes for j in nodes if i != j]

    model = pyo.ConcreteModel()
    model.x = pyo.Var(edges, domain=pyo.Binary)
    model.f = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(costs[i][j] * m.x[i, j] for (i, j) in edges)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def edge_count_rule(m):
        return sum(m.x[i, j] for (i, j) in edges) == n - 1
    model.edge_count = pyo.Constraint(rule=edge_count_rule)

    def degree_rule(m, v):
        return (
            sum(m.x[i, v] for i in nodes if i < v)
            + sum(m.x[v, j] for j in nodes if v < j)
        ) <= max_degree
    model.degree = pyo.Constraint(nodes, rule=degree_rule)

    def cap_rule(m, i, j):
        return m.f[i, j] + m.f[j, i] <= (n - 1) * m.x[i, j]
    model.cap = pyo.Constraint(edges, rule=cap_rule)

    def flow_bal_rule(m, v):
        inflow = sum(m.f[u, v] for u in nodes if u != v)
        outflow = sum(m.f[v, u] for u in nodes if u != v)
        if v == root:
            return outflow - inflow == n - 1
        return inflow - outflow == 1
    model.flow_bal = pyo.Constraint(nodes, rule=flow_bal_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}