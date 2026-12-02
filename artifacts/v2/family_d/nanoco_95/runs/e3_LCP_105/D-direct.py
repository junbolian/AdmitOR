import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    slots = list(range(9))
    edges = [(0, 1), (3, 4), (2, 7), (1, 8), (2, 3), (1, 7), (0, 5), (4, 8), (2, 5), (1, 3)]
    allowed = {
        0: {0, 1, 2, 3, 4, 5, 6, 7, 8},
        1: {1, 2, 3, 5, 6, 7, 8},
        2: {0, 1, 2, 3, 4, 5, 6, 7, 8},
        3: {0, 3, 5, 6},
        4: {0, 1, 2, 3, 5, 6, 7, 8},
        5: {0, 3, 5, 7, 8},
        6: {0, 1, 2, 3, 4, 6, 7, 8},
        7: {3, 4, 5, 7, 8},
        8: {0, 1, 2, 4, 5, 6, 7, 8},
    }
    brand_indices = [(i, b) for i in slots for b in allowed[i]]
    model.x = pyo.Var(brand_indices, domain=pyo.Binary)
    model.max_brand = pyo.Var(domain=pyo.NonNegativeReals)

    def one_brand(mod, i):
        return sum(mod.x[i, b] for b in allowed[i]) == 1
    model.one_brand = pyo.Constraint(slots, rule=one_brand)

    model.different = pyo.ConstraintList()
    for u, v in edges:
        for b in allowed[u] & allowed[v]:
            model.different.add(model.x[u, b] + model.x[v, b] <= 1)

    def bound_max(mod, i):
        return mod.max_brand >= sum(b * mod.x[i, b] for b in allowed[i])
    model.bound_max = pyo.Constraint(slots, rule=bound_max)

    model.obj = pyo.Objective(expr=model.max_brand, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}