import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = list(range(12))
    colors = list(range(12))
    edges = [
        (0, 1), (0, 4), (5, 8), (4, 9), (6, 9), (6, 8), (3, 10),
        (5, 7), (0, 6), (6, 7), (8, 9), (2, 6), (0, 5), (9, 11),
        (0, 8), (2, 11), (0, 11)
    ]
    model.x = pyo.Var(nodes, colors, domain=pyo.Binary)
    model.y = pyo.Var(colors, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.y[c] for c in colors), sense=pyo.minimize)
    model.assign = pyo.Constraint(nodes, rule=lambda m, i: sum(m.x[i, c] for c in colors) == 1)
    model.interfere = pyo.ConstraintList()
    for u, v in edges:
        for c in colors:
            model.interfere.add(model.x[u, c] + model.x[v, c] <= 1)
    model.used = pyo.Constraint(nodes, colors, rule=lambda m, i, c: m.x[i, c] <= m.y[c])
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}