import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
from collections import defaultdict

def solve(params):
    available_edges = params["available_edges"]
    coords = params["coords"]
    distance_matrix = params["distance_matrix"]
    n = 12
    nodes = list(range(n))
    edge_list = list({tuple(sorted(e)) for e in available_edges})
    neighbors = defaultdict(list)
    for u, v in edge_list:
        neighbors[u].append(v)
        neighbors[v].append(u)
    arc_list = [(u, v) for u, v in edge_list] + [(v, u) for u, v in edge_list]
    model = pyo.ConcreteModel()
    model.E = pyo.Set(initialize=edge_list, dimen=2)
    model.A = pyo.Set(initialize=arc_list, dimen=2)
    model.x = pyo.Var(model.E, domain=pyo.Binary)
    model.y = pyo.Var(nodes, domain=pyo.Binary)
    model.f = pyo.Var(model.A, domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=sum(model.y[i] for i in nodes), sense=pyo.maximize)
    model.num_edges = pyo.Constraint(expr=sum(model.x[e] for e in model.E) == n - 1)
    M = n - 2
    def leaf_rule(m, i):
        deg = sum(m.x[tuple(sorted((i, j)))] for j in neighbors[i])
        return deg <= 1 + M * (1 - m.y[i])
    model.leaf_limit = pyo.Constraint(nodes, rule=leaf_rule)
    def cap_rule(m, u, v):
        e = tuple(sorted((u, v)))
        return m.f[u, v] <= (n - 1) * m.x[e]
    model.capacity = pyo.Constraint(model.A, rule=cap_rule)
    def bal_rule(m, i):
        outflow = sum(m.f[i, j] for j in neighbors[i])
        inflow = sum(m.f[j, i] for j in neighbors[i])
        if i == 0:
            return outflow - inflow == n - 1
        else:
            return inflow - outflow == 1
    model.flow_balance = pyo.Constraint(nodes, rule=bal_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}