import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    bandwidth = params["bandwidth"]
    towers = range(8)
    edges = [(0, 1), (2, 4), (2, 7), (3, 7), (1, 4), (2, 3), (0, 5), (2, 5), (3, 5)]
    bigM = sum(bandwidth[i] for i in towers)

    model = pyo.ConcreteModel()
    model.s = pyo.Var(towers, domain=pyo.NonNegativeReals)
    model.M = pyo.Var(domain=pyo.NonNegativeReals)
    model.y = pyo.Var(edges, domain=pyo.Binary)

    model.disj = pyo.ConstraintList()
    for i, j in edges:
        model.disj.add(model.s[i] + bandwidth[i] <= model.s[j] + bigM * (1 - model.y[i, j]))
        model.disj.add(model.s[j] + bandwidth[j] <= model.s[i] + bigM * model.y[i, j])

    model.span = pyo.ConstraintList()
    for i in towers:
        model.span.add(model.s[i] + bandwidth[i] <= model.M)

    model.obj = pyo.Objective(expr=model.M, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}