import pyomo.environ as pyo

def solve(params):
    dist_flat = params["distance_matrix"]
    n = 7
    dist = [[dist_flat[i * n + j] for j in range(n)] for i in range(n)]
    nodes = list(range(n))
    required = [(0, 1), (1, 3), (2, 6), (3, 4), (3, 5), (3, 6), (5, 6)]
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]

    model = pyo.ConcreteModel()
    model.x = pyo.Var(edges, domain=pyo.NonNegativeIntegers)
    for i, j in required:
        model.x[i, j].setlb(1)
    model.k = pyo.Var(nodes, domain=pyo.NonNegativeIntegers)

    def obj_rule(mod):
        return sum(dist[i][j] * mod.x[i, j] for (i, j) in edges)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(mod, v):
        return sum(mod.x[i, j] for (i, j) in edges if i == v or j == v) == 2 * mod.k[v]
    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    from pyomo.contrib.appsi.solvers.highs import Highs
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}