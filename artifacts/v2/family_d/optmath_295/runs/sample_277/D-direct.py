import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = params["n_cities"]
    pos_min = params["position_min"]
    pos_max = params["position_max"]
    cities = list(range(n))
    dist = {(i, j): params[f"dist_{i}_{j}"] for i in cities for j in cities if i != j}
    model = pyo.ConcreteModel()
    model.x = pyo.Var(list(dist.keys()), domain=pyo.Binary)
    model.u = pyo.Var(cities, domain=pyo.Reals, bounds=(pos_min, pos_max))
    model.u[0].fix(pos_min)

    def out_rule(m, i):
        return sum(m.x[i, j] for j in cities if j != i) == 1
    model.out_degree = pyo.Constraint(cities, rule=out_rule)

    def in_rule(m, j):
        return sum(m.x[i, j] for i in cities if i != j) == 1
    model.in_degree = pyo.Constraint(cities, rule=in_rule)

    def pos_lb_rule(m, i):
        if i == 0:
            return pyo.Constraint.Skip
        return m.u[i] >= pos_min + 1
    model.pos_lb = pyo.Constraint(cities, rule=pos_lb_rule)

    M = pos_max - pos_min

    def mtz_rule(m, i, j):
        if i == j or j == 0:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + M * m.x[i, j] <= M - 1
    model.mtz = pyo.Constraint(cities, cities, rule=mtz_rule)

    model.obj = pyo.Objective(
        expr=sum(dist[i, j] * model.x[i, j] for i, j in dist),
        sense=pyo.minimize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}