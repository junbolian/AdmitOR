import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = 8
    cities = range(n)
    arcs = [(i, j) for i in cities for j in cities if i != j]
    dist = {(i, j): params[f"dist_{i}_{j}"] for (i, j) in arcs}

    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(cities, bounds=(0, n - 1))
    model.u[0].fix(0)

    model.obj = pyo.Objective(
        expr=sum(dist[i, j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    def out_rule(mod, i):
        return sum(mod.x[i, j] for j in cities if j != i) == 1

    def in_rule(mod, j):
        return sum(mod.x[i, j] for i in cities if i != j) == 1

    model.out_con = pyo.Constraint(cities, rule=out_rule)
    model.in_con = pyo.Constraint(cities, rule=in_rule)

    def mtz_rule(mod, i, j):
        if j == 0:
            return pyo.Constraint.Skip
        return mod.u[j] >= mod.u[i] + 1 - n * (1 - mod.x[i, j])

    model.mtz = pyo.Constraint(arcs, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}