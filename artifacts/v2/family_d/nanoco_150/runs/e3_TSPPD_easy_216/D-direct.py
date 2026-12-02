import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist = {}
    for i in range(7):
        for j in range(7):
            if i < j:
                val = params[f"dist_{i}_{j}"]
                dist[(i, j)] = val
                dist[(j, i)] = val
            elif i == j:
                dist[(i, j)] = 0

    model = pyo.ConcreteModel()
    model.N = pyo.RangeSet(0, 6)
    model.C = pyo.RangeSet(1, 6)
    model.A = pyo.Set(
        initialize=[(i, j) for i in range(7) for j in range(7) if i != j],
        dimen=2,
    )
    model.CC = pyo.Set(
        initialize=[(i, j) for i in range(1, 7) for j in range(1, 7) if i != j],
        dimen=2,
    )

    model.x = pyo.Var(model.A, domain=pyo.Binary)
    model.u = pyo.Var(model.C, bounds=(1, 6))

    def obj_rule(mdl):
        return sum(dist[i, j] * mdl.x[i, j] for i, j in mdl.A)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def out_degree(mdl, i):
        return sum(mdl.x[i, j] for j in range(7) if j != i) == 1

    def in_degree(mdl, j):
        return sum(mdl.x[i, j] for i in range(7) if i != j) == 1

    model.out_con = pyo.Constraint(model.N, rule=out_degree)
    model.in_con = pyo.Constraint(model.N, rule=in_degree)

    def mtz_rule(mdl, i, j):
        return mdl.u[i] - mdl.u[j] + 6 * mdl.x[i, j] <= 5

    model.mtz_con = pyo.Constraint(model.CC, rule=mtz_rule)

    model.prec_con = pyo.ConstraintList()
    for p, d in [(6, 2), (5, 4), (1, 3)]:
        model.prec_con.add(model.u[p] + 1 <= model.u[d])

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}