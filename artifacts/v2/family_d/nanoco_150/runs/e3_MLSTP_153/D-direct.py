import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_nodes = params["num_nodes"]
    candidate_edges = params["candidate_edges"]
    leaf_reward = params["leaf_reward"]
    leaf_degree_target = params["leaf_degree_target"]
    _ = params["node_coords"]
    _ = params["node_0_x"]
    _ = params["node_0_y"]
    _ = params["node_1_x"]
    _ = params["node_1_y"]
    _ = params["node_2_x"]
    _ = params["node_2_y"]
    _ = params["node_3_x"]
    _ = params["node_3_y"]
    _ = params["node_4_x"]
    _ = params["node_4_y"]
    _ = params["node_5_x"]
    _ = params["node_5_y"]
    _ = params["node_6_x"]
    _ = params["node_6_y"]
    _ = params["node_7_x"]
    _ = params["node_7_y"]
    _ = params["node_8_x"]
    _ = params["node_8_y"]
    _ = params["node_9_x"]
    _ = params["node_9_y"]
    _ = params["node_10_x"]
    _ = params["node_10_y"]
    _ = params["node_11_x"]
    _ = params["node_11_y"]
    _ = params["num_candidate_edges"]
    _ = params["distance_matrix"]

    n = int(num_nodes)
    N = range(n)
    edge_tuples = [tuple(sorted(tuple(e))) for e in candidate_edges]
    deg_values = list(range(n))
    matching_ks = [k for k in deg_values if abs(k - leaf_degree_target) < 1e-6]

    model = pyo.ConcreteModel()
    model.Edges = pyo.Set(initialize=edge_tuples)
    model.x = pyo.Var(model.Edges, domain=pyo.Binary)
    model.deg = pyo.Expression(
        N,
        rule=lambda mod, i: sum(mod.x[e] for e in mod.Edges if i in e)
    )
    model.DegVals = pyo.Set(initialize=deg_values)
    model.b = pyo.Var(N, model.DegVals, domain=pyo.Binary)

    def one_deg_rule(mod, i):
        return sum(mod.b[i, k] for k in deg_values) == 1
    model.one_deg = pyo.Constraint(N, rule=one_deg_rule)

    def deg_link_rule(mod, i):
        return mod.deg[i] == sum(k * mod.b[i, k] for k in deg_values)
    model.deg_link = pyo.Constraint(N, rule=deg_link_rule)

    model.y = pyo.Expression(
        N,
        rule=lambda mod, i: sum(mod.b[i, k] for k in matching_ks)
    )
    model.obj = pyo.Objective(
        expr=leaf_reward * sum(model.y[i] for i in N),
        sense=pyo.maximize
    )
    model.num_edges = pyo.Constraint(
        expr=sum(model.x[e] for e in model.Edges) == n - 1
    )

    arcs = []
    for u, v in edge_tuples:
        arcs.append((u, v))
        arcs.append((v, u))
    model.Arcs = pyo.Set(initialize=arcs, dimen=2)
    model.f = pyo.Var(model.Arcs, domain=pyo.NonNegativeReals)
    Mflow = n - 1

    def cap_rule(mod, u, v):
        e = (min(u, v), max(u, v))
        return mod.f[u, v] <= Mflow * mod.x[e]
    model.capacity = pyo.Constraint(model.Arcs, rule=cap_rule)

    root = 0
    def balance_rule(mod, k):
        in_flow = sum(mod.f[j, k] for j in N if (j, k) in mod.Arcs)
        out_flow = sum(mod.f[k, j] for j in N if (k, j) in mod.Arcs)
        if k == root:
            return out_flow - in_flow == Mflow
        else:
            return in_flow - out_flow == 1
    model.flow_balance = pyo.Constraint(N, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}