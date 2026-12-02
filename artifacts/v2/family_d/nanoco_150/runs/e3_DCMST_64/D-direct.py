import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
from itertools import combinations

def solve(params):
    n = int(params["num_branches"])
    max_deg = params["max_degree"]
    nodes = list(range(1, n + 1))
    edges = [(i, j) for i in nodes for j in nodes if i < j]

    def cost_key(i, j):
        if j < 10:
            return f"cost_{i}{j}"
        return f"cost_{i}_{j}"

    costs = {(i, j): params[cost_key(i, j)] for i, j in edges}

    model = pyo.ConcreteModel()
    model.x = pyo.Var(edges, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(costs[e] * model.x[e] for e in edges),
        sense=pyo.minimize,
    )

    model.edge_count = pyo.Constraint(
        expr=sum(model.x[e] for e in edges) == n - 1
    )

    def degree_rule(m, k):
        return sum(m.x[i, j] for i, j in edges if i == k or j == k) <= max_deg

    model.degree = pyo.Constraint(nodes, rule=degree_rule)

    model.subtour = pyo.ConstraintList()
    for r in range(2, n):
        for S in combinations(nodes, r):
            Sset = set(S)
            expr = sum(model.x[i, j] for i, j in edges if i in Sset and j in Sset)
            model.subtour.add(expr <= r - 1)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}