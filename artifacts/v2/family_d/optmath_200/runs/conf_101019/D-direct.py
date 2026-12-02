import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = int(params["num_cities"])
    cities = range(n)
    arcs = [(i, j) for i in cities for j in cities if i != j]
    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(cities, domain=pyo.Reals)
    model.u[0].fix(params["u0_fixed"])
    for i in cities:
        if i != 0:
            model.u[i].setlb(params["u_lower_bound"])
            model.u[i].setub(params["u_upper_bound"])
    model.obj = pyo.Objective(
        expr=sum(params[f"distance_{i}_{j}"] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )
    model.out_degree = pyo.Constraint(
        cities,
        rule=lambda m, i: sum(m.x[i, j] for j in cities if j != i) == 1,
    )
    model.in_degree = pyo.Constraint(
        cities,
        rule=lambda m, j: sum(m.x[i, j] for i in cities if i != j) == 1,
    )
    def mtz_rule(m, i, j):
        if j != 0:
            return m.u[i] - m.u[j] + n * m.x[i, j] <= n - 1
        return pyo.Constraint.Skip
    model.mtz = pyo.Constraint(arcs, rule=mtz_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}