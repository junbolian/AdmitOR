import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = int(params["n_cities"])
    max_pos = params["max_position"]
    model = pyo.ConcreteModel()
    cities = list(range(n))
    arcs = [(i, j) for i in cities for j in cities if i != j]
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(cities, bounds=(0, max_pos))
    model.u[0].fix(0)

    def obj_rule(m):
        return sum(params[f"c_{i}_{j}"] * m.x[i, j] for (i, j) in arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def out_degree(m, i):
        return sum(m.x[i, j] for j in cities if j != i) == 1
    model.out_degree = pyo.Constraint(cities, rule=out_degree)

    def in_degree(m, j):
        return sum(m.x[i, j] for i in cities if i != j) == 1
    model.in_degree = pyo.Constraint(cities, rule=in_degree)

    non_start = [k for k in cities if k != 0]

    def mtz(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + max_pos * m.x[i, j] <= max_pos - 1
    model.mtz = pyo.Constraint(non_start, non_start, rule=mtz)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}