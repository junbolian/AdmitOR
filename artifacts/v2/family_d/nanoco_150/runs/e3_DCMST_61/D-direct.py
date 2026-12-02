import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    coords = params["device_coordinates"]
    dist = params["distance_matrix"]
    Dmax = params["max_degree"]
    n = len(coords)
    model = pyo.ConcreteModel()
    N = range(n)
    edges = [(i, j) for i in N for j in N if i < j]
    arcs = [(i, j) for i in N for j in N if i != j]
    model.x = pyo.Var(edges, within=pyo.Binary)
    model.f = pyo.Var(arcs, within=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(dist[i][j] * mod.x[i, j] for (i, j) in edges)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    model.edge_count = pyo.Constraint(
        expr=sum(model.x[i, j] for (i, j) in edges) == n - 1
    )

    def deg_rule(mod, k):
        return sum(mod.x[i, j] for (i, j) in edges if i == k or j == k) <= Dmax
    model.degree_limit = pyo.Constraint(N, rule=deg_rule)

    def flow_bal_rule(mod, k):
        inflow = sum(mod.f[i, k] for i in N if i != k)
        outflow = sum(mod.f[k, j] for j in N if j != k)
        if k == 0:
            return outflow - inflow == n - 1
        else:
            return inflow - outflow == 1
    model.flow_balance = pyo.Constraint(N, rule=flow_bal_rule)

    def cap_rule(mod, i, j):
        e = (i, j) if i < j else (j, i)
        return mod.f[i, j] <= (n - 1) * mod.x[e]
    model.capacity = pyo.Constraint(arcs, rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}