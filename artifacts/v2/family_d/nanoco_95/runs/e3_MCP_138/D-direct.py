import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    durations = params["durations"]
    conflicts = params["conflicts"]
    n = len(durations)
    bigM = sum(durations[i] for i in range(n))
    model = pyo.ConcreteModel()
    model.F = pyo.RangeSet(0, n - 1)
    model.start = pyo.Var(model.F, domain=pyo.NonNegativeReals)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    def compl_rule(m, i):
        return m.start[i] + durations[i] <= m.makespan
    model.compl = pyo.Constraint(model.F, rule=compl_rule)

    model.K = pyo.Set(initialize=range(len(conflicts)))
    model.prec = pyo.Var(model.K, domain=pyo.Binary)

    def disj1_rule(m, k):
        i, j = conflicts[k]
        return m.start[i] + durations[i] <= m.start[j] + bigM * (1 - m.prec[k])
    model.disj1 = pyo.Constraint(model.K, rule=disj1_rule)

    def disj2_rule(m, k):
        i, j = conflicts[k]
        return m.start[j] + durations[j] <= m.start[i] + bigM * m.prec[k]
    model.disj2 = pyo.Constraint(model.K, rule=disj2_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}