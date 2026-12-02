import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    n = 7
    cities = list(range(n))
    arcs = [(i, j) for i in cities for j in cities if i != j]
    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(range(1, n), bounds=(1, n - 1))
    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for (i, j) in arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def out_rule(mdl, i):
        return sum(mdl.x[i, j] for j in cities if j != i) == 1
    model.out_degree = pyo.Constraint(cities, rule=out_rule)
    def in_rule(mdl, j):
        return sum(mdl.x[i, j] for i in cities if i != j) == 1
    model.in_degree = pyo.Constraint(cities, rule=in_rule)
    M = n - 1
    def mtz_rule(mdl, i, j):
        if i == j or j == 0:
            return pyo.Constraint.Skip
        ui = 0 if i == 0 else mdl.u[i]
        return mdl.u[j] >= ui + 1 - M * (1 - mdl.x[i, j])
    model.position = pyo.Constraint(cities, cities, rule=mtz_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}