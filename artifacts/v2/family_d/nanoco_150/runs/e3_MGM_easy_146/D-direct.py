import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n_slots = params["n_slots"]
    edges = params["edges"]
    model = pyo.ConcreteModel()
    edge_indices = range(len(edges))
    model.x = pyo.Var(edge_indices, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.x[e] for e in edge_indices), sense=pyo.maximize)
    def degree_rule(mod, i):
        return sum(mod.x[e] for e in edge_indices if i in edges[e]) <= 1
    model.degree = pyo.Constraint(range(n_slots), rule=degree_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}