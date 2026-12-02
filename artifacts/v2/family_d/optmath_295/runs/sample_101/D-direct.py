import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    coverage_scores = params["coverage_scores"]
    num_centers = params["num_centers"]
    nodes = [0, 1, 2, 3, 4]
    d = {}
    idx = 0
    for i in nodes:
        for j in nodes:
            if i != j:
                d[(i, j)] = coverage_scores[idx]
                idx += 1
    pairs = [(i, j) for i in nodes for j in nodes if i != j]
    model = pyo.ConcreteModel()
    model.nodes = pyo.Set(initialize=nodes)
    model.pairs = pyo.Set(initialize=pairs, dimen=2)
    model.x = pyo.Var(model.nodes, domain=pyo.Binary)
    model.z = pyo.Var(model.pairs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(d[i, j] * model.z[i, j] for i, j in model.pairs),
        sense=pyo.maximize,
    )
    model.center_count = pyo.Constraint(
        expr=sum(model.x[i] for i in model.nodes) == num_centers
    )
    def z_le_xi(mdl, i, j):
        return mdl.z[i, j] <= mdl.x[i]
    model.z_le_xi = pyo.Constraint(model.pairs, rule=z_le_xi)
    def z_le_xj(mdl, i, j):
        return mdl.z[i, j] <= mdl.x[j]
    model.z_le_xj = pyo.Constraint(model.pairs, rule=z_le_xj)
    def z_ge_and(mdl, i, j):
        return mdl.z[i, j] >= mdl.x[i] + mdl.x[j] - 1
    model.z_ge_and = pyo.Constraint(model.pairs, rule=z_ge_and)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}