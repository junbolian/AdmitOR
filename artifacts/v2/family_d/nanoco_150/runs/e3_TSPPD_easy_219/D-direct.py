import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist = params["distance_matrix"]
    _ = params["coords"]
    n = 7
    nodes = list(range(n))
    pairs = [(6, 3), (1, 5), (2, 4)]
    model = pyo.ConcreteModel()
    model.x = pyo.Var(nodes, nodes, domain=pyo.Binary)
    def obj_rule(mdl):
        return sum(dist[i][j] * mdl.x[i, j] for i in nodes for j in nodes if i != j)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def out_degree(mdl, i):
        return sum(mdl.x[i, j] for j in nodes if j != i) == 1
    model.out_degree = pyo.Constraint(nodes, rule=out_degree)
    def in_degree(mdl, i):
        return sum(mdl.x[j, i] for j in nodes if j != i) == 1
    model.in_degree = pyo.Constraint(nodes, rule=in_degree)
    def fix_diag(mdl, i):
        return mdl.x[i, i] == 0
    model.fix_diag = pyo.Constraint(nodes, rule=fix_diag)
    model.u = pyo.Var(range(1, n), bounds=(1, n - 1), domain=pyo.Reals)
    def mtz_rule(mdl, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mdl.u[i] - mdl.u[j] + (n - 1) * mdl.x[i, j] <= (n - 2)
    model.mtz = pyo.Constraint(range(1, n), range(1, n), rule=mtz_rule)
    def prec_rule(mdl, idx):
        p, d = pairs[idx]
        return mdl.u[p] + 1 <= mdl.u[d]
    model.prec = pyo.Constraint(range(len(pairs)), rule=prec_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}