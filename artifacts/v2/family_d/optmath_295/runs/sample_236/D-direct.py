import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    bin_capacity = params["bin_capacity"]
    item_weights = params["item_weights"]
    n_items = len(item_weights)
    n_bins = n_items

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_items - 1)
    model.B = pyo.RangeSet(0, n_bins - 1)
    model.x = pyo.Var(model.I, model.B, domain=pyo.Binary)
    model.y = pyo.Var(model.B, domain=pyo.Binary)

    def obj_rule(m):
        return sum(m.y[b] for b in m.B)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(m, i):
        return sum(m.x[i, b] for b in m.B) == 1
    model.assign = pyo.Constraint(model.I, rule=assign_rule)

    def cap_rule(m, b):
        return sum(item_weights[i] * m.x[i, b] for i in m.I) <= bin_capacity * m.y[b]
    model.cap = pyo.Constraint(model.B, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}