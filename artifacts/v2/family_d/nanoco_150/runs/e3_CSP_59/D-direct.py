import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    bar_length = params["bar_length"]
    order_28 = params["order_28"]
    order_38 = params["order_38"]
    order_21 = params["order_21"]
    piece_length_28 = params["piece_length_28"]
    piece_length_38 = params["piece_length_38"]
    piece_length_21 = params["piece_length_21"]

    patterns = []
    max_a = int(bar_length // piece_length_28) if piece_length_28 > 0 else 0
    max_b = int(bar_length // piece_length_38) if piece_length_38 > 0 else 0
    max_c = int(bar_length // piece_length_21) if piece_length_21 > 0 else 0
    for a in range(max_a + 1):
        for b in range(max_b + 1):
            for c in range(max_c + 1):
                if (a * piece_length_28 + b * piece_length_38 + c * piece_length_21 <= bar_length
                        and a + b + c > 0):
                    patterns.append((a, b, c))

    model = pyo.ConcreteModel()
    model.P = pyo.Set(initialize=range(len(patterns)))
    model.x = pyo.Var(model.P, domain=pyo.NonNegativeIntegers)

    def total_bars(m):
        return sum(m.x[p] for p in m.P)
    model.obj = pyo.Objective(rule=total_bars, sense=pyo.minimize)

    def cover_28(m):
        return sum(patterns[p][0] * m.x[p] for p in m.P) == order_28
    model.cover_28 = pyo.Constraint(rule=cover_28)

    def cover_38(m):
        return sum(patterns[p][1] * m.x[p] for p in m.P) == order_38
    model.cover_38 = pyo.Constraint(rule=cover_38)

    def cover_21(m):
        return sum(patterns[p][2] * m.x[p] for p in m.P) == order_21
    model.cover_21 = pyo.Constraint(rule=cover_21)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}