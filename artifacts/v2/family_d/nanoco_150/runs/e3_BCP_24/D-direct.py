import math
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    turnaround = params["turnaround"]
    pairs = [(0, 1), (0, 2), (0, 3), (0, 5), (0, 6), (0, 7), (1, 7), (2, 4), (2, 6), (2, 7), (3, 6), (4, 6), (4, 7), (5, 7)]
    max_d = max(turnaround) if turnaround else 0
    req = 0
    for dd in turnaround:
        g = math.ceil(dd) if dd > 0 else 0
        if g > req:
            req = g
    UB = 7 * req
    bigM = UB + (max_d if max_d > 0 else 0) + 1
    model = pyo.ConcreteModel()
    model.t = pyo.Var(range(8), domain=pyo.NonNegativeIntegers, bounds=(0, UB))
    model.makespan = pyo.Var(domain=pyo.NonNegativeIntegers, bounds=(0, UB))
    model.prec = pyo.Var(range(14), domain=pyo.Binary)
    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)
    model.ms_cons = pyo.ConstraintList()
    for ii in range(8):
        model.ms_cons.add(model.t[ii] <= model.makespan)
    model.sep_cons = pyo.ConstraintList()
    for kk in range(14):
        uu, vv = pairs[kk]
        dd = turnaround[kk]
        model.sep_cons.add(model.t[uu] >= model.t[vv] + dd - bigM * (1 - model.prec[kk]))
        model.sep_cons.add(model.t[vv] >= model.t[uu] + dd - bigM * model.prec[kk])
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}