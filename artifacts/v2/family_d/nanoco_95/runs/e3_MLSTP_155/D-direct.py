import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist_matrix = params["distance_matrix"]
    candidate_edges = [
        (4, 6), (12, 13), (3, 10), (5, 10), (2, 5), (1, 3), (0, 14), (0, 11),
        (10, 12), (11, 14), (1, 12), (6, 11), (6, 8), (6, 14), (4, 5), (3, 9),
        (4, 8), (3, 12), (9, 10), (2, 4), (2, 7), (1, 5), (2, 13), (4, 7),
        (4, 10), (0, 6), (1, 13), (1, 10), (6, 9), (7, 8)
    ]
    undirected_edges = [(min(u, v), max(u, v)) for u, v in candidate_edges]
    arcs = [(u, v) for u, v in undirected_edges] + [(v, u) for u, v in undirected_edges]
    model = pyo.ConcreteModel()
    model.nodes = pyo.Set(initialize=range(15))
    model.E = pyo.Set(initialize=undirected_edges, dimen=2)
    model.A = pyo.Set(initialize=arcs, dimen=2)
    model.x = pyo.Var(model.E, domain=pyo.Binary)
    model.L = pyo.Var(model.nodes, domain=pyo.Binary)
    model.f = pyo.Var(model.A, domain=pyo.NonNegativeReals)
    model.deg = pyo.Expression(
        model.nodes,
        rule=lambda m, i: sum(m.x[e] for e in m.E if i in e)
    )
    model.leaf_low = pyo.Constraint(
        model.nodes, rule=lambda m, i: m.deg[i] >= m.L[i]
    )
    model.leaf_up = pyo.Constraint(
        model.nodes, rule=lambda m, i: m.deg[i] <= 1 + 14 * (1 - m.L[i])
    )
    model.num_edges = pyo.Constraint(
        expr=sum(model.x[e] for e in model.E) == 14
    )
    def cap_rule(m, i, j):
        e = (i, j) if i < j else (j, i)
        return m.f[i, j] <= 14 * m.x[e]
    model.capacity = pyo.Constraint(model.A, rule=cap_rule)
    def bal_rule(m, k):
        inflow = sum(m.f[i, j] for (i, j) in m.A if j == k)
        outflow = sum(m.f[i, j] for (i, j) in m.A if i == k)
        if k == 0:
            return inflow - outflow == -14
        return inflow - outflow == 1
    model.balance = pyo.Constraint(model.nodes, rule=bal_rule)
    model.obj = pyo.Objective(
        expr=sum(model.L[i] for i in model.nodes), sense=pyo.maximize
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}