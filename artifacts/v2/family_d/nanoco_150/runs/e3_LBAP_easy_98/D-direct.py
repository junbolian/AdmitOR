import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    processing_time = params["processing_time"]
    n = 5
    model = pyo.ConcreteModel()
    model.M = pyo.RangeSet(0, n - 1)
    model.J = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.M, model.J, domain=pyo.Binary)
    model.T = pyo.Var(domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(expr=model.T, sense=pyo.minimize)

    def machine_rule(m, i):
        return sum(m.x[i, j] for j in m.J) == 1
    model.machine_con = pyo.Constraint(model.M, rule=machine_rule)

    def job_rule(m, j):
        return sum(m.x[i, j] for i in m.M) == 1
    model.job_con = pyo.Constraint(model.J, rule=job_rule)

    def bottleneck_rule(m, i, j):
        return m.T >= processing_time[i][j] * m.x[i, j]
    model.bottleneck_con = pyo.Constraint(model.M, model.J, rule=bottleneck_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}