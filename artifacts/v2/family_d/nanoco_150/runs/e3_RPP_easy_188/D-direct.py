import itertools
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    distance = params["distance_matrix"]
    nodes = list(range(7))
    all_edges = [(i, j) for i in nodes for j in nodes if i < j]
    req_edges = [(0, 1), (0, 5), (1, 5), (1, 6), (2, 3), (4, 6)]

    model = pyo.ConcreteModel()
    model.x = pyo.Var(all_edges, domain=pyo.NonNegativeIntegers)
    for e in req_edges:
        model.x[e].setlb(1)
    model.z = pyo.Var(nodes, domain=pyo.NonNegativeIntegers)

    def parity_rule(m, v):
        return sum(m.x[i, j] for (i, j) in all_edges if i == v or j == v) == 2 * m.z[v]

    model.parity = pyo.Constraint(nodes, rule=parity_rule)

    model.connectivity = pyo.ConstraintList()
    other = [1, 2, 3, 4, 5, 6]
    for r in range(1, 7):
        for S in itertools.combinations(other, r):
            Sset = set(S)
            cut_expr = sum(
                model.x[(i, j)]
                for (i, j) in all_edges
                if (i in Sset) != (j in Sset)
            )
            model.connectivity.add(cut_expr >= 1)

    def obj_rule(m):
        return sum(distance[i][j] * m.x[i, j] for (i, j) in all_edges)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}