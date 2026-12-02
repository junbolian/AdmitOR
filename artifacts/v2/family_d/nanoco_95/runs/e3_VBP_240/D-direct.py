import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    weights = params["weights"]
    num_items = len(weights)
    num_dims = len(capacity)
    max_bins = num_items

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, num_items - 1)
    model.K = pyo.RangeSet(0, max_bins - 1)
    model.D = pyo.RangeSet(0, num_dims - 1)

    model.x = pyo.Var(model.I, model.K, domain=pyo.Binary)
    model.y = pyo.Var(model.K, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(mod.y[k] for k in mod.K)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(mod, i):
        return sum(mod.x[i, k] for k in mod.K) == 1
    model.assign = pyo.Constraint(model.I, rule=assign_rule)

    def cap_rule(mod, k, d):
        return sum(weights[i][d] * mod.x[i, k] for i in mod.I) <= capacity[d] * mod.y[k]
    model.cap = pyo.Constraint(model.K, model.D, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}