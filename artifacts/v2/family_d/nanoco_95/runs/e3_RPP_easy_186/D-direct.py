import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    D = [list(row) for row in params["distance_matrix"]]
    D[2][4] = params["asymmetric_pair_2_4"]
    D[4][2] = params["asymmetric_pair_4_2"]
    req_edges = [tuple(edge) for edge in params["required_edge_set"]]
    non_req_edges = [tuple(edge) for edge in params["non_required_edge_set"]]
    num_graph_edges = params["num_graph_edges"]
    num_required_edges = params["num_required_edges"]
    required_edge_ratio = params["required_edge_ratio"]
    model = pyo.ConcreteModel()
    model.ARCS = pyo.Set(initialize=[(i, j) for i in range(9) for j in range(9) if i != j], dimen=2)
    model.x = pyo.Var(model.ARCS, domain=pyo.NonNegativeIntegers)
    model.REQ = pyo.Set(initialize=req_edges, dimen=2)
    def obj_rule(mdl):
        return sum(D[i][j] * mdl.x[i, j] for i, j in mdl.ARCS)
    model.min_cost = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def balance_rule(mdl, k):
        outflow = sum(mdl.x[k, j] for j in range(9) if j != k)
        inflow = sum(mdl.x[i, k] for i in range(9) if i != k)
        return outflow == inflow
    model.flow_balance = pyo.Constraint(range(9), rule=balance_rule)
    def cover_rule(mdl, u, v):
        return mdl.x[u, v] + mdl.x[v, u] >= 1
    model.service_cover = pyo.Constraint(model.REQ, rule=cover_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.min_cost))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}