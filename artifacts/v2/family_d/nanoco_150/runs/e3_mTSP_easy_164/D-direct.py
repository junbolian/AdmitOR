import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist = params["distance_matrix"]
    K = params["fleet_size"]
    nodes = list(range(9))
    customers = list(range(1, 9))
    N = 8

    model = pyo.ConcreteModel()
    model.x = pyo.Var(nodes, nodes, domain=pyo.Binary)
    model.u = pyo.Var(customers, bounds=(1, N))

    def obj_rule(mdl):
        return sum(dist[i][j] * mdl.x[i, j] for i in nodes for j in nodes if i != j)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def fix_diag(mdl, i):
        return mdl.x[i, i] == 0
    model.fix_diag = pyo.Constraint(nodes, rule=fix_diag)

    def out_cust(mdl, i):
        return sum(mdl.x[i, j] for j in nodes if j != i) == 1
    model.out_cust = pyo.Constraint(customers, rule=out_cust)

    def in_cust(mdl, i):
        return sum(mdl.x[j, i] for j in nodes if j != i) == 1
    model.in_cust = pyo.Constraint(customers, rule=in_cust)

    def depot_out(mdl):
        return sum(mdl.x[0, j] for j in customers) == K
    model.depot_out = pyo.Constraint(rule=depot_out)

    def depot_in(mdl):
        return sum(mdl.x[j, 0] for j in customers) == K
    model.depot_in = pyo.Constraint(rule=depot_in)

    def mtz_rule(mdl, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mdl.u[i] - mdl.u[j] + N * mdl.x[i, j] <= N - 1
    model.mtz = pyo.Constraint(customers, customers, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}