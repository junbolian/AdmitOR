import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    lots = [0, 1, 2]
    stations = [0, 1, 2]
    p = {(i, j): params[f"p_{i}_{j}"] for i in lots for j in stations}
    M = sum(p.values()) + 1
    model.S = pyo.Var(lots, stations, domain=pyo.NonNegativeReals)
    model.C = pyo.Var(lots, stations, domain=pyo.NonNegativeReals)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)
    pairs = [(0, 1), (0, 2), (1, 2)]
    model.y = pyo.Var(pairs, stations, domain=pyo.Binary)

    def completion_rule(m, i, j):
        return m.C[i, j] == m.S[i, j] + p[i, j]
    model.completion = pyo.Constraint(lots, stations, rule=completion_rule)

    model.lot_prec = pyo.ConstraintList()
    for i in lots:
        for j in range(2):
            model.lot_prec.add(model.C[i, j] <= model.S[i, j + 1])

    model.disjunctive = pyo.ConstraintList()
    for (i, k) in pairs:
        for j in stations:
            model.disjunctive.add(model.C[i, j] <= model.S[k, j] + M * (1 - model.y[i, k, j]))
            model.disjunctive.add(model.C[k, j] <= model.S[i, j] + M * model.y[i, k, j])

    model.ms_def = pyo.ConstraintList()
    for i in lots:
        model.ms_def.add(model.makespan >= model.C[i, 2])

    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}