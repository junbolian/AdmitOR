import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist = params["distance_matrix"]
    n = len(dist)
    nodes = list(range(n))
    arcs = [(i, j) for i in nodes for j in nodes if i != j]

    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(range(1, n), bounds=(1, n - 1))

    model.obj = pyo.Objective(
        expr=sum(dist[i][j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    def leave_rule(mdl, i):
        return sum(mdl.x[i, j] for j in nodes if j != i) == 1

    model.leave = pyo.Constraint(nodes, rule=leave_rule)

    def enter_rule(mdl, j):
        return sum(mdl.x[i, j] for i in nodes if i != j) == 1

    model.enter = pyo.Constraint(nodes, rule=enter_rule)

    def mtz_rule(mdl, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mdl.u[i] - mdl.u[j] + (n - 1) * mdl.x[i, j] <= n - 2

    model.mtz = pyo.Constraint(range(1, n), range(1, n), rule=mtz_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}