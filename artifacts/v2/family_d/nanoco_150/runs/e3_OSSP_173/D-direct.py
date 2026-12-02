import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    proc = params["processing_times"]
    n = 3
    model = pyo.ConcreteModel()
    model.Jobs = pyo.RangeSet(0, n - 1)
    model.Machs = pyo.RangeSet(0, n - 1)
    model.p = pyo.Param(model.Jobs, model.Machs, initialize=lambda mo, j, k: proc[j][k])
    bigM = sum(proc[j][k] for j in range(n) for k in range(n))
    model.start = pyo.Var(model.Jobs, model.Machs, within=pyo.NonNegativeReals)
    model.makespan = pyo.Var(within=pyo.NonNegativeReals)
    model.JobPairs = pyo.Set(dimen=2, initialize=[(j, k) for j in range(n) for k in range(n) if j < k])
    model.MachPairs = pyo.Set(dimen=2, initialize=[(a, b) for a in range(n) for b in range(n) if a < b])
    model.job_before = pyo.Var(model.JobPairs, model.Machs, within=pyo.Binary)
    model.mach_before = pyo.Var(model.Jobs, model.MachPairs, within=pyo.Binary)
    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)

    def makespan_rule(mo, j, k):
        return mo.makespan >= mo.start[j, k] + mo.p[j, k]
    model.makespan_con = pyo.Constraint(model.Jobs, model.Machs, rule=makespan_rule)

    def mach_prec1(mo, j, k, r):
        return mo.start[k, r] >= mo.start[j, r] + mo.p[j, r] - bigM * (1 - mo.job_before[j, k, r])
    model.mach_prec1 = pyo.Constraint(model.JobPairs, model.Machs, rule=mach_prec1)

    def mach_prec2(mo, j, k, r):
        return mo.start[j, r] >= mo.start[k, r] + mo.p[k, r] - bigM * mo.job_before[j, k, r]
    model.mach_prec2 = pyo.Constraint(model.JobPairs, model.Machs, rule=mach_prec2)

    def job_prec1(mo, j, a, b):
        return mo.start[j, b] >= mo.start[j, a] + mo.p[j, a] - bigM * (1 - mo.mach_before[j, a, b])
    model.job_prec1 = pyo.Constraint(model.Jobs, model.MachPairs, rule=job_prec1)

    def job_prec2(mo, j, a, b):
        return mo.start[j, a] >= mo.start[j, b] + mo.p[j, b] - bigM * mo.mach_before[j, a, b]
    model.job_prec2 = pyo.Constraint(model.Jobs, model.MachPairs, rule=job_prec2)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}