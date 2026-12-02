import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    edges = [(0, 1), (0, 4), (0, 5), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (2, 5), (3, 4), (3, 7), (4, 6), (4, 7), (5, 6), (5, 7), (6, 7)]
    model.x = pyo.Var(edges, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.x[e] for e in edges), sense=pyo.maximize)
    def match_rule(m, i):
        return sum(m.x[e] for e in edges if i in e) <= 1
    model.match_con = pyo.Constraint(range(8), rule=match_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'failed'}