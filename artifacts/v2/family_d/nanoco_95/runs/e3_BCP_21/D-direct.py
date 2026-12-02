import math
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    weights = params["separation_weight"]
    max_d = max(weights) if weights else 0
    max_d = max(max_d, 0)
    space = math.ceil(max_d)
    U = 7 * space
    BIG = U + max_d + 1
    model = pyo.ConcreteModel()
    model.tracks = pyo.Var(range(8), domain=pyo.NonNegativeIntegers, bounds=(0, U))
    model.span = pyo.Var(domain=pyo.NonNegativeIntegers, bounds=(0, U))
    model.order = pyo.Var(range(12), domain=pyo.Binary)
    model.min_span = pyo.Objective(expr=model.span, sense=pyo.minimize)
    model.cover = pyo.ConstraintList()
    for i in range(8):
        model.cover.add(model.span >= model.tracks[i])
    edges = [(0, 1), (0, 2), (1, 3), (1, 4), (1, 5), (2, 7), (3, 4), (3, 5), (4, 5), (4, 6), (4, 7), (5, 6)]
    model.separations = pyo.ConstraintList()
    for k in range(12):
        u, v = edges[k]
        d = weights[k]
        y = model.order[k]
        model.separations.add(model.tracks[u] - model.tracks[v] >= d - BIG * (1 - y))
        model.separations.add(model.tracks[v] - model.tracks[u] >= d - BIG * y)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.min_span))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}