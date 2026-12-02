import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    costs = [params[f"cost_{i}"] for i in range(10)]
    N = range(10)
    C = range(1, 10)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(N, N, domain=pyo.Binary)
    model.u = pyo.Var(C, bounds=(1, 9), domain=pyo.Reals)

    def obj_rule(m):
        return sum(costs[i][j] * m.x[i, j] for i in N for j in N if i != j)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def out_rule(m, i):
        return sum(m.x[i, j] for j in N if i != j) == 1
    model.out_degree = pyo.Constraint(N, rule=out_rule)

    def in_rule(m, j):
        return sum(m.x[i, j] for i in N if i != j) == 1
    model.in_degree = pyo.Constraint(N, rule=in_rule)

    def noself_rule(m, i):
        return m.x[i, i] == 0
    model.no_loop = pyo.Constraint(N, rule=noself_rule)

    def mtz_rule(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + 9 * m.x[i, j] <= 8
    model.mtz_con = pyo.Constraint(C, C, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}