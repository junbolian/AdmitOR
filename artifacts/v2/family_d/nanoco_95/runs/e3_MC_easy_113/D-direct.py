import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_capacities = params["arc_capacities"]
    arc_unit_costs = params["arc_unit_costs"]
    coords = params["coords"]
    arcs = [
        (0, 1), (0, 2), (0, 3), (0, 7),
        (1, 2), (1, 5),
        (2, 3), (2, 5), (2, 6),
        (3, 4), (3, 5),
        (4, 5), (4, 6), (4, 7),
        (5, 6), (5, 7),
        (6, 7),
    ]
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(8), bounds=(0, 1))
    model.y = pyo.Var(range(17), domain=pyo.NonNegativeReals)

    def y_def(m, k):
        i, j = arcs[k]
        return m.y[k] >= m.x[i] - m.x[j]

    model.edge_cut = pyo.Constraint(range(17), rule=y_def)
    model.x[0].fix(1.0)
    model.x[7].fix(0.0)
    model.obj = pyo.Objective(
        expr=sum(arc_capacities[k] * model.y[k] for k in range(17)),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}