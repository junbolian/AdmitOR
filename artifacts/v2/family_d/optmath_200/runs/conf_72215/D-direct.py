import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    bin_capacity = params["bin_capacity"]
    item_weights = params["item_weights"]
    num_bins = params["num_bins"]
    num_items = params["num_items"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, num_items - 1)
    model.J = pyo.RangeSet(0, num_bins - 1)

    model.x = pyo.Var(model.I, model.J, domain=pyo.Binary)
    model.y = pyo.Var(model.J, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(mdl.y[j] for j in mdl.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) == 1
    model.assign = pyo.Constraint(model.I, rule=assign_rule)

    def cap_rule(mdl, j):
        return sum(item_weights[i] * mdl.x[i, j] for i in mdl.I) <= bin_capacity * mdl.y[j]
    model.cap = pyo.Constraint(model.J, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}