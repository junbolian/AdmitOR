import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    link_weights = params["link_weights"]
    cell_capacities = params["cell_capacities"]
    edges = [
        (0, 1), (0, 2), (0, 3), (0, 5), (0, 7),
        (1, 5), (1, 7),
        (2, 3), (2, 6), (2, 7), (2, 8),
        (3, 7),
        (4, 5), (4, 6),
        (5, 7), (5, 8),
    ]
    model = pyo.ConcreteModel()
    model.E = pyo.RangeSet(0, len(edges) - 1)
    model.x = pyo.Var(model.E, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(link_weights[i] * mdl.x[i] for i in mdl.E)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def cap_rule(mdl, v):
        incident = [i for i, (a, b) in enumerate(edges) if a == v or b == v]
        return sum(mdl.x[i] for i in incident) <= cell_capacities[v]

    model.cap = pyo.Constraint(range(9), rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}