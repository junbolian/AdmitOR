import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    vm_demands = params["vm_demands"]
    server_capacity = params["server_capacity"]
    n = len(vm_demands)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(n), range(n), domain=pyo.Binary)
    model.y = pyo.Var(range(n), domain=pyo.Binary)
    model.assign_con = pyo.ConstraintList()
    for i in range(n):
        model.assign_con.add(sum(model.x[i, j] for j in range(n)) == 1)
    model.cap_con = pyo.ConstraintList()
    for j in range(n):
        model.cap_con.add(
            sum(vm_demands[i] * model.x[i, j] for i in range(n))
            <= server_capacity * model.y[j]
        )
    model.obj = pyo.Objective(expr=sum(model.y[j] for j in range(n)), sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}