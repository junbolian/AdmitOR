import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    num_doctors = params["num_doctors"]
    num_patients = params["num_patients"]

    model = pyo.ConcreteModel()
    model.doctors = pyo.RangeSet(0, num_doctors - 1)
    model.patients = pyo.RangeSet(0, num_patients - 1)
    model.x = pyo.Var(model.doctors, model.patients, within=pyo.Binary)

    def obj_rule(m):
        return sum(cost_matrix[i][j] * m.x[i, j] for i in m.doctors for j in m.patients)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def doctor_assign_rule(m, i):
        return sum(m.x[i, j] for j in m.patients) == 1

    model.doctor_assign = pyo.Constraint(model.doctors, rule=doctor_assign_rule)

    def patient_assign_rule(m, j):
        return sum(m.x[i, j] for i in m.doctors) <= 1

    model.patient_assign = pyo.Constraint(model.patients, rule=patient_assign_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or solver failed'}