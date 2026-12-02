import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = [0, 1, 2, 3, 4]
    others = [1, 2, 3, 4]
    dist = {(i, j): params[f"dist_{i}_{j}"] for i in cities for j in cities if i != j}
    model.x = pyo.Var([(i, j) for i in cities for j in cities if i != j], domain=pyo.Binary)
    u_min = params["u_min"]
    u_max = params["u_max"]
    model.u = pyo.Var(others, bounds=(u_min, u_max))
    M = u_max - u_min + 1

    model.obj = pyo.Objective(
        expr=sum(dist[i, j] * model.x[i, j] for i in cities for j in cities if i != j),
        sense=pyo.minimize,
    )

    def out_rule(m, i):
        return sum(m.x[i, j] for j in cities if j != i) == 1
    model.out_degree = pyo.Constraint(cities, rule=out_rule)

    def in_rule(m, j):
        return sum(m.x[i, j] for i in cities if i != j) == 1
    model.in_degree = pyo.Constraint(cities, rule=in_rule)

    def seq_lb(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[j] >= m.u[i] + 1 - M * (1 - m.x[i, j])
    model.seq_lower = pyo.Constraint(others, others, rule=seq_lb)

    def seq_ub(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[j] <= m.u[i] + 1 + M * (1 - m.x[i, j])
    model.seq_upper = pyo.Constraint(others, others, rule=seq_ub)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}