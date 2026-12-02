import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    cities = [0, 1, 2, 3, 4]
    non_depot = [1, 2, 3, 4]
    arcs = [(i, j) for i in cities for j in cities if i != j]

    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(non_depot, domain=pyo.Integers, bounds=(1, 4))

    def depart_rule(m, i):
        return sum(m.x[i, j] for j in cities if j != i) == 1
    model.depart = pyo.Constraint(cities, rule=depart_rule)

    def arrive_rule(m, j):
        return sum(m.x[i, j] for i in cities if i != j) == 1
    model.arrive = pyo.Constraint(cities, rule=arrive_rule)

    def mtz_rule(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[j] >= m.u[i] + 1 - 4 * (1 - m.x[i, j])
    model.mtz = pyo.Constraint(non_depot, non_depot, rule=mtz_rule)

    def obj_rule(m):
        return sum(cost[i][j] * m.x[i, j] for (i, j) in arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}