import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = [0, 1, 2, 3]
    others = [1, 2, 3]
    arcs = [(i, j) for i in cities for j in cities if i != j]
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(others, bounds=(0, 3))
    def obj_rule(m):
        return sum(params["cost_{}_{}".format(i, j)] * m.x[i, j] for (i, j) in arcs)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def out_rule(m, i):
        return sum(m.x[i, j] for j in cities if j != i) == 1
    model.out_degree = pyo.Constraint(cities, rule=out_rule)
    def in_rule(m, j):
        return sum(m.x[i, j] for i in cities if i != j) == 1
    model.in_degree = pyo.Constraint(cities, rule=in_rule)
    def mtz_rule(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[j] >= m.u[i] + 1 - 3 * (1 - m.x[i, j])
    model.mtz_con = pyo.Constraint(others, others, rule=mtz_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}