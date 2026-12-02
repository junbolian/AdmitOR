import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = 12
    for i in range(n):
        _ = params["coordinates_{}".format(i)]
    dist = params["distance_matrix"]
    max_degree = params["max_degree"]

    model = pyo.ConcreteModel()
    nodes = range(n)
    edge_list = [(i, j) for i in nodes for j in nodes if i < j]
    arc_list = [(i, j) for i in nodes for j in nodes if i != j]

    model.edge_set = pyo.Set(initialize=edge_list, dimen=2)
    model.arc_set = pyo.Set(initialize=arc_list, dimen=2)
    model.x = pyo.Var(model.edge_set, within=pyo.Binary)
    model.f = pyo.Var(model.arc_set, within=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(dist[i][j] * m.x[i, j] for i, j in m.edge_set)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    model.edge_count = pyo.Constraint(
        expr=sum(model.x[i, j] for i, j in model.edge_set) == n - 1
    )

    def deg_rule(m, k):
        return sum(m.x[i, j] for i, j in m.edge_set if i == k or j == k) <= max_degree
    model.degree_con = pyo.Constraint(nodes, rule=deg_rule)

    def flow_bal_rule(m, k):
        inflow = sum(m.f[i, k] for i in nodes if i != k)
        outflow = sum(m.f[k, j] for j in nodes if j != k)
        if k == 0:
            return inflow - outflow == 1 - n
        return inflow - outflow == 1
    model.flow_bal = pyo.Constraint(nodes, rule=flow_bal_rule)

    def cap_fwd_rule(m, i, j):
        return m.f[i, j] <= (n - 1) * m.x[i, j]
    model.cap_fwd = pyo.Constraint(model.edge_set, rule=cap_fwd_rule)

    def cap_bwd_rule(m, i, j):
        return m.f[j, i] <= (n - 1) * m.x[i, j]
    model.cap_bwd = pyo.Constraint(model.edge_set, rule=cap_bwd_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}