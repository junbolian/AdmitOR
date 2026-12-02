import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    coords = params["coords"]
    n = len(coords)
    model = pyo.ConcreteModel()
    N = range(n)
    model.x = pyo.Var(N, N, within=pyo.Binary)
    model.u = pyo.Var(range(1, n), bounds=(1, n - 1))

    def obj_rule(mod):
        return sum(cost_matrix[i][j] * mod.x[i, j] for i in N for j in N if i != j)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def leave_rule(mod, i):
        return sum(mod.x[i, j] for j in N if j != i) == 1
    model.leave = pyo.Constraint(N, rule=leave_rule)

    def enter_rule(mod, j):
        return sum(mod.x[i, j] for i in N if i != j) == 1
    model.enter = pyo.Constraint(N, rule=enter_rule)

    def no_loop_rule(mod, i):
        return mod.x[i, i] == 0
    model.no_loop = pyo.Constraint(N, rule=no_loop_rule)

    def mtz_rule(mod, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mod.u[i] - mod.u[j] + (n - 1) * mod.x[i, j] <= n - 2
    model.mtz = pyo.Constraint(range(1, n), range(1, n), rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}