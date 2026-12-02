import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    peaks = range(4)
    aminos = range(5)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(peaks, aminos, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost_matrix[i][j] * mdl.x[i, j] for i in peaks for j in aminos)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def peak_rule(mdl, i):
        return sum(mdl.x[i, j] for j in aminos) <= 1
    model.peak_con = pyo.Constraint(peaks, rule=peak_rule)

    def amino_rule(mdl, j):
        return sum(mdl.x[i, j] for i in peaks) <= 1
    model.amino_con = pyo.Constraint(aminos, rule=amino_rule)

    def total_rule(mdl):
        return sum(mdl.x[i, j] for i in peaks for j in aminos) == 2
    model.total_con = pyo.Constraint(rule=total_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}