import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    edges = [
        (0, 1), (0, 3), (0, 5), (0, 6), (0, 7),
        (1, 2), (1, 4), (1, 5), (1, 6),
        (2, 4), (2, 7),
        (3, 4),
        (4, 5), (4, 6), (4, 7),
        (5, 7),
        (6, 7),
    ]
    model.edges = pyo.Set(initialize=edges, dimen=2)
    model.x = pyo.Var(model.edges, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(mdl.x[e] for e in mdl.edges)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def degree_rule(mdl, n):
        return sum(mdl.x[i, j] for (i, j) in mdl.edges if i == n or j == n) <= 1

    model.degree = pyo.Constraint(range(8), rule=degree_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}