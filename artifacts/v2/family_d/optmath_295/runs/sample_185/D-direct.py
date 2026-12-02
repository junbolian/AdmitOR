import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cities = [0, 1, 2, 3, 4, 5, 6]
    n = 7
    arcs = [(i, j) for i in cities for j in cities if i != j]
    dist = {(i, j): params[f"distance_{i}_{j}"] for i, j in arcs}
    pos_min = params["position_min"]
    pos_max = params["position_max"]

    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=arcs, dimen=2)
    model.x = pyo.Var(model.arcs, domain=pyo.Binary)
    model.u = pyo.Var(cities, domain=pyo.Reals)
    for i in cities:
        model.u[i].setlb(pos_min)
        model.u[i].setub(pos_max)

    model.obj = pyo.Objective(
        expr=sum(dist[i, j] * model.x[i, j] for i, j in arcs),
        sense=pyo.minimize,
    )

    def leave_rule(mdl, i):
        return sum(mdl.x[i, j] for j in cities if j != i) == 1

    model.leave = pyo.Constraint(cities, rule=leave_rule)

    def enter_rule(mdl, j):
        return sum(mdl.x[i, j] for i in cities if i != j) == 1

    model.enter = pyo.Constraint(cities, rule=enter_rule)

    def mtz_rule(mdl, i, j):
        if i == j or i == 0 or j == 0:
            return pyo.Constraint.Skip
        return mdl.u[i] - mdl.u[j] + n * mdl.x[i, j] <= n - 1

    model.mtz = pyo.Constraint(cities, cities, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}