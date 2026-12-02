import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = [0, 1, 2, 3, 4]
    arcs = [(i, j) for i in cities for j in cities if i != j]
    cost = {(i, j): params[f"cost_{i}_{j}"] for (i, j) in arcs}

    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(cities, domain=pyo.Reals)
    for i in (1, 2, 3, 4):
        model.u[i].setlb(1)
        model.u[i].setub(4)

    model.obj = pyo.Objective(
        expr=sum(cost[i, j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    def out_degree(m, i):
        return sum(m.x[i, j] for j in cities if j != i) == 1

    model.out_degree = pyo.Constraint(cities, rule=out_degree)

    def in_degree(m, j):
        return sum(m.x[i, j] for i in cities if i != j) == 1

    model.in_degree = pyo.Constraint(cities, rule=in_degree)

    def mtz(m, i, j):
        if i == 0 or j == 0 or i == j:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + 5 * m.x[i, j] <= 4

    model.mtz = pyo.Constraint(cities, cities, rule=mtz)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}