import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist = params["distance_matrix"]
    params["depot_x"]
    params["depot_y"]
    params["node1_x"]
    params["node1_y"]
    params["node2_x"]
    params["node2_y"]
    params["node3_x"]
    params["node3_y"]
    params["node4_x"]
    params["node4_y"]
    params["node5_x"]
    params["node5_y"]
    params["node6_x"]
    params["node6_y"]
    n = int(params["num_nodes"])
    params["num_requisitions"]
    nodes = range(n)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(nodes, nodes, domain=pyo.Binary)
    def fix_diag_rule(mdl, i):
        return mdl.x[i, i] == 0
    model.fix_diag = pyo.Constraint(nodes, rule=fix_diag_rule)
    def obj_rule(mdl):
        return sum(dist[i][j] * mdl.x[i, j] for i in nodes for j in nodes if i != j)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def out_rule(mdl, i):
        return sum(mdl.x[i, j] for j in nodes if j != i) == 1
    model.out_degree = pyo.Constraint(nodes, rule=out_rule)
    def in_rule(mdl, i):
        return sum(mdl.x[j, i] for j in nodes if j != i) == 1
    model.in_degree = pyo.Constraint(nodes, rule=in_rule)
    cust = range(1, n)
    model.u = pyo.Var(cust, bounds=(1, n - 1), domain=pyo.Reals)
    def mtz_rule(mdl, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mdl.u[i] - mdl.u[j] + (n - 1) * mdl.x[i, j] <= n - 2
    model.mtz = pyo.Constraint(cust, cust, rule=mtz_rule)
    precs = [(4, 6), (5, 1), (2, 3)]
    def prec_rule(mdl, idx):
        p, d = precs[idx]
        return mdl.u[p] + 1 <= mdl.u[d]
    model.precedence = pyo.Constraint(range(len(precs)), rule=prec_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}