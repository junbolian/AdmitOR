import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    edge_list = [
        (0, 1), (0, 2), (0, 3), (0, 4), (0, 6), (0, 7),
        (1, 2), (1, 3), (1, 4), (1, 5),
        (2, 3),
        (3, 5), (3, 6), (3, 7),
        (4, 5),
        (5, 6),
        (6, 7)
    ]
    model.edges = pyo.Set(initialize=range(len(edge_list)))
    model.select = pyo.Var(model.edges, domain=pyo.Binary)

    incidents = {n: [i for i, (u, v) in enumerate(edge_list) if u == n or v == n] for n in range(8)}

    def degree_rule(model, n):
        return sum(model.select[i] for i in incidents[n]) <= 1

    model.degree = pyo.Constraint(range(8), rule=degree_rule)
    model.obj = pyo.Objective(expr=sum(model.select[i] for i in model.edges), sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}