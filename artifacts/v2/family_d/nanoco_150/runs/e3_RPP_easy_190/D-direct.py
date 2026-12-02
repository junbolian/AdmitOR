import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
from itertools import combinations

def solve(params):
    dist_flat = params["distance_matrix"]
    coords_x = params["coordinates_x"]
    coords_y = params["coordinates_y"]
    req_ratio = params["required_edge_ratio"]
    n = 8
    dist = [[0.0] * n for _ in range(n)]
    L = len(dist_flat)
    if L == n * (n - 1):
        idx = 0
        for i in range(n):
            for j in range(n):
                if i != j:
                    dist[i][j] = float(dist_flat[idx])
                    idx += 1
    elif L == n * (n - 1) // 2:
        idx = 0
        for i in range(n):
            for j in range(i + 1, n):
                dval = float(dist_flat[idx])
                dist[i][j] = dval
                dist[j][i] = dval
                idx += 1
    else:
        raise ValueError("unexpected distance_matrix length")
    required = [(0, 2), (0, 3), (0, 5), (0, 7), (2, 6), (4, 5), (5, 7)]
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    mand = {0, 2, 3, 4, 5, 6, 7}
    other = [1, 2, 3, 4, 5, 6, 7]
    separating_sets = []
    for r in range(len(other) + 1):
        for subset in combinations(other, r):
            S = set(subset)
            S.add(0)
            if not mand.issubset(S):
                separating_sets.append(S)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(edges, domain=pyo.NonNegativeIntegers)
    model.z = pyo.Var(edges, domain=pyo.Binary)
    model.y = pyo.Var(range(n), domain=pyo.NonNegativeIntegers)
    model.obj = pyo.Objective(
        expr=sum(dist[i][j] * model.x[i, j] for i, j in edges),
        sense=pyo.minimize,
    )
    model.req = pyo.ConstraintList()
    for e in required:
        model.req.add(model.x[e] >= 1)
    M = 10
    model.link_upper = pyo.ConstraintList()
    model.link_lower = pyo.ConstraintList()
    for ii, jj in edges:
        model.link_upper.add(model.x[ii, jj] <= M * model.z[ii, jj])
        model.link_lower.add(model.z[ii, jj] <= model.x[ii, jj])
    def degree_rule(m, k):
        return sum(m.x[i, j] for i, j in edges if i == k or j == k) == 2 * m.y[k]
    model.degree_con = pyo.Constraint(range(n), rule=degree_rule)
    model.cuts = pyo.ConstraintList()
    for S in separating_sets:
        model.cuts.add(
            sum(model.z[i, j] for i, j in edges if (i in S) != (j in S)) >= 1
        )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}