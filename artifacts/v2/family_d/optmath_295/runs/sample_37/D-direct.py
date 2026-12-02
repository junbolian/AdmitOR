import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    n_assignments = params["n_assignments"]
    model = pyo.ConcreteModel()
    peaks = range(4)
    aminos = range(5)
    model.x = pyo.Var(peaks, aminos, domain=pyo.Binary)

    def obj_rule(m):
        return sum(cost_matrix[i][j] * m.x[i, j] for i in peaks for j in aminos)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def peak_rule(m, i):
        return sum(m.x[i, j] for j in aminos) <= 1
    model.peak_con = pyo.Constraint(peaks, rule=peak_rule)

    def amino_rule(m, j):
        return sum(m.x[i, j] for i in peaks) <= 1
    model.amino_con = pyo.Constraint(aminos, rule=amino_rule)

    def total_rule(m):
        return sum(m.x[i, j] for i in peaks for j in aminos) == n_assignments
    model.total_con = pyo.Constraint(rule=total_rule)

    model.restrict1 = pyo.Constraint(expr=model.x[0, 1] + model.x[2, 4] <= 1)
    model.restrict2 = pyo.Constraint(expr=model.x[1, 1] + model.x[2, 4] <= 1)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'solve failed'}