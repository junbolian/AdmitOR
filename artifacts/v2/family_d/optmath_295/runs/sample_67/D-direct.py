import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    hub_costs = params["hub_costs"]
    model = pyo.ConcreteModel()
    hubs = range(1, 16)
    routes = range(1, 17)
    coverage = {
        1: [2, 3, 4, 7, 11, 13],
        2: [10, 12, 15],
        3: [1, 5, 6, 8, 11, 12, 13, 14],
        4: [2, 3, 4, 6, 7, 10, 12, 14],
        5: [1, 2, 3, 10, 13],
        6: [1, 2, 3, 6, 8, 10, 11, 12, 14],
        7: [3, 4, 5, 7, 8, 10, 11, 13, 14],
        8: [1, 2, 3, 7, 9, 12, 13],
        9: [1, 4, 7, 10, 12, 13, 14],
        10: [1, 3, 4, 5, 7, 10, 11, 13, 14, 15],
        11: [1, 4, 7, 9, 13, 14],
        12: [3, 4, 6, 8, 10, 11, 12, 13, 14, 15],
        13: [1, 2, 4, 5, 7, 11, 13, 14],
        14: [1, 4, 5, 6, 9, 12, 14, 15],
        15: [2, 6, 7, 12, 13, 14],
        16: [1, 4, 8, 11, 12, 14, 15],
    }
    model.x = pyo.Var(hubs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(hub_costs[h - 1] * model.x[h] for h in hubs),
        sense=pyo.minimize,
    )

    def cover_rule(mod, r):
        return sum(mod.x[h] for h in coverage[r]) >= 1

    model.cover = pyo.Constraint(routes, rule=cover_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}