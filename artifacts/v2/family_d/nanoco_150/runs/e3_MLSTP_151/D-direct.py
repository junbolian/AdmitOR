import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_nodes = params["num_nodes"]
    num_edges = params["num_edges"]
    edge_list = params["edge_list"]
    coordinates = params["coordinates"]
    distance_matrix = params["distance_matrix"]

    model = pyo.ConcreteModel()
    node_set = range(num_nodes)
    edge_set = range(num_edges)

    incident = [[] for _ in node_set]
    for e_idx in edge_set:
        edge = edge_list[e_idx]
        u = int(edge[0])
        v = int(edge[1])
        incident[u].append(e_idx)
        incident[v].append(e_idx)

    model.x = pyo.Var(edge_set, domain=pyo.Binary)
    model.y = pyo.Var(node_set, domain=pyo.Binary)

    arc_list = []
    for e_idx in edge_set:
        edge = edge_list[e_idx]
        u = int(edge[0])
        v = int(edge[1])
        arc_list.append((u, v, e_idx))
        arc_list.append((v, u, e_idx))
    arc_set = range(len(arc_list))
    model.f = pyo.Var(arc_set, domain=pyo.NonNegativeReals)

    model.tree_size = pyo.Constraint(expr=sum(model.x[e] for e in edge_set) == num_nodes - 1)

    def deg_expr(i):
        return sum(model.x[e] for e in incident[i])

    def deg_ge_rule(mod, i):
        return deg_expr(i) >= 1
    model.deg_ge = pyo.Constraint(node_set, rule=deg_ge_rule)

    def leaf_up_rule(mod, i):
        return deg_expr(i) <= 1 + (num_nodes - 2) * (1 - mod.y[i])
    model.leaf_up = pyo.Constraint(node_set, rule=leaf_up_rule)

    def leaf_lo_rule(mod, i):
        return deg_expr(i) >= 2 * (1 - mod.y[i])
    model.leaf_lo = pyo.Constraint(node_set, rule=leaf_lo_rule)

    root = 0
    def flow_bal_rule(mod, i):
        net = 0
        for a in arc_set:
            tail, head, _ = arc_list[a]
            if head == i:
                net += mod.f[a]
            if tail == i:
                net -= mod.f[a]
        if i == root:
            return net == 1 - num_nodes
        else:
            return net == 1
    model.flow_balance = pyo.Constraint(node_set, rule=flow_bal_rule)

    def flow_cap_rule(mod, a):
        _, _, e_idx = arc_list[a]
        return mod.f[a] <= (num_nodes - 1) * mod.x[e_idx]
    model.flow_capacity = pyo.Constraint(arc_set, rule=flow_cap_rule)

    model.obj = pyo.Objective(expr=sum(model.y[i] for i in node_set), sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}