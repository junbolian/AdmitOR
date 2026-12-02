import itertools
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    master_width = params["master_width"]
    order_quantities = params["order_quantities"]
    finished_widths = params["finished_widths"]
    n_items = len(finished_widths)
    max_per_item = [master_width // w for w in finished_widths]
    patterns = []
    for combo in itertools.product(*[range(m + 1) for m in max_per_item]):
        used = sum(c * w for c, w in zip(combo, finished_widths))
        if 0 < used <= master_width:
            patterns.append(combo)
    model = pyo.ConcreteModel()
    model.P = pyo.Set(initialize=list(range(len(patterns))))
    model.I = pyo.RangeSet(0, n_items - 1)
    model.x = pyo.Var(model.P, domain=pyo.NonNegativeIntegers)
    def cover_rule(m, i):
        return sum(patterns[p][i] * m.x[p] for p in m.P) == order_quantities[i]
    model.cover = pyo.Constraint(model.I, rule=cover_rule)
    model.obj = pyo.Objective(expr=sum(model.x[p] for p in model.P), sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}