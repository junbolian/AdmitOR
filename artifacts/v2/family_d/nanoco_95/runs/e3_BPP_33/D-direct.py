import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    item_sizes = params["item_sizes"]
    block_capacity = params["block_capacity"]
    n = len(item_sizes)
    items = range(n)
    bins = range(n)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(items, bins, domain=pyo.Binary)
    model.y = pyo.Var(bins, domain=pyo.Binary)
    def obj_rule(mdl):
        return sum(mdl.y[b] for b in bins)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def assign_rule(mdl, i):
        return sum(mdl.x[i, b] for b in bins) == 1
    model.assign = pyo.Constraint(items, rule=assign_rule)
    def capacity_rule(mdl, b):
        return sum(item_sizes[i] * mdl.x[i, b] for i in items) <= block_capacity * mdl.y[b]
    model.capacity = pyo.Constraint(bins, rule=capacity_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}