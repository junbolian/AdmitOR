import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    p = params["processing_time_per_operation"]
    bigM = params["big_M"]
    model = pyo.ConcreteModel()
    jobs = [0, 1, 2]
    operations = [0, 1]
    model.start = pyo.Var(jobs, operations, domain=pyo.NonNegativeReals)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)
    disj_indices = [(j, k, o) for j in jobs for k in jobs if j < k for o in operations]
    model.precede = pyo.Var(disj_indices, domain=pyo.Binary)
    model.objective = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    def job_precedence_rule(m, j):
        return m.start[j, 1] >= m.start[j, 0] + p
    model.job_precedence = pyo.Constraint(jobs, rule=job_precedence_rule)

    def machine_seq1_rule(m, j, k, o):
        return m.start[j, o] + p <= m.start[k, o] + bigM * (1 - m.precede[j, k, o])
    model.machine_seq1 = pyo.Constraint(disj_indices, rule=machine_seq1_rule)

    def machine_seq2_rule(m, j, k, o):
        return m.start[k, o] + p <= m.start[j, o] + bigM * m.precede[j, k, o]
    model.machine_seq2 = pyo.Constraint(disj_indices, rule=machine_seq2_rule)

    def makespan_rule(m, j, o):
        return m.makespan >= m.start[j, o] + p
    model.makespan_constraint = pyo.Constraint(jobs, operations, rule=makespan_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}