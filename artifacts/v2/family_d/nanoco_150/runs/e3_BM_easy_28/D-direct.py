import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    link_weights = params["link_weights"]
    port_limits = params["port_limits"]
    edges = [
        (0, 1), (0, 3), (0, 5), (0, 6), (0, 7),
        (1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
        (2, 3), (2, 4), (2, 7),
        (3, 4), (3, 5),
        (4, 5), (4, 6), (4, 7),
        (5, 7),
        (6, 7),
    ]
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(len(edges)), domain=pyo.Binary)

    def obj_rule(m):
        return sum(link_weights[i] * m.x[i] for i in range(len(edges)))

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def degree_rule(m, n):
        incident = [i for i, (u, v) in enumerate(edges) if u == n or v == n]
        return sum(m.x[i] for i in incident) <= port_limits[n]

    model.degree = pyo.Constraint(range(8), rule=degree_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}