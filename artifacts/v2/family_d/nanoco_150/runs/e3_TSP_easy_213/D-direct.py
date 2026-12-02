import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    T = params["travel_time_matrix"]
    n = 8
    nodes = list(range(n))
    customers = list(range(1, n))

    model = pyo.ConcreteModel()
    model.x = pyo.Var([(i, j) for i in nodes for j in nodes if i != j], domain=pyo.Binary)
    model.u = pyo.Var(customers, bounds=(1, n - 1))

    def obj_rule(mdl):
        return sum(T[i][j] * mdl.x[i, j] for i in nodes for j in nodes if i != j)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def out_degree(mdl, i):
        return sum(mdl.x[i, j] for j in nodes if j != i) == 1
    model.out_con = pyo.Constraint(nodes, rule=out_degree)

    def in_degree(mdl, j):
        return sum(mdl.x[i, j] for i in nodes if i != j) == 1
    model.in_con = pyo.Constraint(nodes, rule=in_degree)

    def mtz_rule(mdl, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mdl.u[i] - mdl.u[j] + (n - 1) * mdl.x[i, j] <= n - 2
    model.mtz = pyo.Constraint(customers, customers, rule=mtz_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}