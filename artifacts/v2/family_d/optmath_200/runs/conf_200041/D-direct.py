import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    item_weights = params["item_weights"]
    bin_capacity = params["bin_capacity"]
    n = len(item_weights)
    model = pyo.ConcreteModel()
    model.Items = pyo.RangeSet(0, n - 1)
    model.Bins = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.Items, model.Bins, domain=pyo.Binary)
    model.y = pyo.Var(model.Bins, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(model.y[b] for b in model.Bins), sense=pyo.minimize
    )
    def assign_once(mdl, i):
        return sum(mdl.x[i, b] for b in mdl.Bins) == 1
    model.assign_once = pyo.Constraint(model.Items, rule=assign_once)
    def capacity(mdl, b):
        return (
            sum(item_weights[i] * mdl.x[i, b] for i in mdl.Items)
            <= bin_capacity * mdl.y[b]
        )
    model.capacity = pyo.Constraint(model.Bins, rule=capacity)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}