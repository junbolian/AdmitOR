import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacities = params["capacities"]
    weights = params["weights"]
    num_items = len(weights)
    num_dims = len(capacities)
    num_bins = num_items

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, num_items - 1)
    model.B = pyo.RangeSet(0, num_bins - 1)
    model.D = pyo.RangeSet(0, num_dims - 1)

    model.x = pyo.Var(model.I, model.B, domain=pyo.Binary)
    model.y = pyo.Var(model.B, domain=pyo.Binary)

    def obj_rule(m):
        return sum(m.y[b] for b in m.B)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(m, i):
        return sum(m.x[i, b] for b in m.B) == 1
    model.assign = pyo.Constraint(model.I, rule=assign_rule)

    def cap_rule(m, b, d):
        return sum(weights[i][d] * m.x[i, b] for i in m.I) <= capacities[d] * m.y[b]
    model.cap = pyo.Constraint(model.B, model.D, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}