import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    n = 6
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(n), range(n), within=pyo.Binary)
    model.T = pyo.Var(within=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.T, sense=pyo.minimize)
    model.mach_assign = pyo.ConstraintList()
    for i in range(n):
        model.mach_assign.add(sum(model.x[i, j] for j in range(n)) == 1)
    model.job_assign = pyo.ConstraintList()
    for j in range(n):
        model.job_assign.add(sum(model.x[i, j] for i in range(n)) == 1)
    model.bottleneck = pyo.ConstraintList()
    for i in range(n):
        for j in range(n):
            model.bottleneck.add(model.T >= cost_matrix[i][j] * model.x[i, j])
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}