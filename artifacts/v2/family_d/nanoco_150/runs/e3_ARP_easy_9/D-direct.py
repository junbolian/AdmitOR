import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4, 5, 6, 7]
    edges = [(i, j) for i in nodes for j in nodes if i < j]
    required_edges = [(0, 1), (0, 3), (0, 6), (1, 5), (1, 6), (2, 3), (2, 4), (5, 7)]
    model.x = pyo.Var(edges, domain=pyo.NonNegativeIntegers)
    for e in required_edges:
        model.x[e].setlb(1)
    model.z = pyo.Var(nodes, domain=pyo.NonNegativeIntegers)
    model.degree_con = pyo.ConstraintList()
    for v in nodes:
        incident = sum(model.x[i, j] for (i, j) in edges if i == v or j == v)
        model.degree_con.add(incident == 2 * model.z[v])
    model.obj = pyo.Objective(
        expr=sum(params[f"dist_{i}_{j}"] * model.x[i, j] for (i, j) in edges),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}