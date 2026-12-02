import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    durations = params["durations"]
    interference_edges = params["interference_edges"]
    n = len(durations)
    edges = [tuple(e) for e in interference_edges]
    M = sum(durations)

    model = pyo.ConcreteModel()
    model.devices = pyo.RangeSet(0, n - 1)
    model.edges = pyo.Set(initialize=edges, dimen=2)

    model.start = pyo.Var(model.devices, domain=pyo.NonNegativeReals)
    model.horizon = pyo.Var(domain=pyo.NonNegativeReals)
    model.before = pyo.Var(model.edges, domain=pyo.Binary)

    def end_rule(m, i):
        return m.start[i] + durations[i] <= m.horizon

    model.end_con = pyo.Constraint(model.devices, rule=end_rule)

    def no_overlap1(m, i, j):
        return m.start[i] + durations[i] <= m.start[j] + M * (1 - m.before[i, j])

    def no_overlap2(m, i, j):
        return m.start[j] + durations[j] <= m.start[i] + M * m.before[i, j]

    model.no_ov1 = pyo.Constraint(model.edges, rule=no_overlap1)
    model.no_ov2 = pyo.Constraint(model.edges, rule=no_overlap2)

    model.obj = pyo.Objective(expr=model.horizon, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}