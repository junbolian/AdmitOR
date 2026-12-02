import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    N = [0, 1, 2, 3, 4]
    model.x = pyo.Var(N, domain=pyo.Binary)
    arcs = [(i, j) for i in N for j in N if i != j]
    model.y = pyo.Var(arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(params[f"pair_score_{i}_{j}"] * model.y[i, j] for i, j in arcs),
        sense=pyo.maximize,
    )
    model.card = pyo.Constraint(expr=sum(model.x[i] for i in N) == 2)

    def ub_i(m, i, j):
        return m.y[i, j] <= m.x[i]

    model.ub_i = pyo.Constraint(arcs, rule=ub_i)

    def ub_j(m, i, j):
        return m.y[i, j] <= m.x[j]

    model.ub_j = pyo.Constraint(arcs, rule=ub_j)

    def lb(m, i, j):
        return m.y[i, j] >= m.x[i] + m.x[j] - 1

    model.lb = pyo.Constraint(arcs, rule=lb)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}