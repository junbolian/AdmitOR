import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    depot_coordinates = params["depot_coordinates"]
    intersection_coordinates = params["intersection_coordinates"]
    distance_matrix = params["distance_matrix"]
    required_segment_relations = params["required_segment_relations"]
    num_required_segments = params["num_required_segments"]
    num_intersections = params["num_intersections"]
    num_trucks = params["num_trucks"]
    n = num_intersections
    dist = distance_matrix
    model = pyo.ConcreteModel()
    nodes = list(range(n))
    edge_list = [(i, j) for i in nodes for j in nodes if i < j]
    model.x = pyo.Var(edge_list, domain=pyo.NonNegativeIntegers)
    req_edges = set()
    must_nodes = set([0])
    for pair in required_segment_relations:
        a = int(pair[0])
        b = int(pair[1])
        if a > b:
            a, b = b, a
        req_edges.add((a, b))
        must_nodes.add(a)
        must_nodes.add(b)
    def req_const(mdl, i, j):
        if (i, j) in req_edges:
            return mdl.x[i, j] >= 1
        return pyo.Constraint.Skip
    model.required = pyo.Constraint(edge_list, rule=req_const)
    model.yy = pyo.Var(nodes, domain=pyo.NonNegativeIntegers)
    def deg_const(mdl, k):
        s = sum(mdl.x[i, j] for (i, j) in edge_list if i == k or j == k)
        return s == 2 * mdl.yy[k]
    model.degree = pyo.Constraint(nodes, rule=deg_const)
    M = 2 * n
    model.z = pyo.Var(edge_list, domain=pyo.Binary)
    def xz_link(mdl, i, j):
        return mdl.x[i, j] <= M * mdl.z[i, j]
    model.link_upper = pyo.Constraint(edge_list, rule=xz_link)
    def zx_link(mdl, i, j):
        return mdl.z[i, j] <= mdl.x[i, j]
    model.link_lower = pyo.Constraint(edge_list, rule=zx_link)
    arc_list = [(i, j) for i in nodes for j in nodes if i != j]
    model.flow = pyo.Var(arc_list, domain=pyo.NonNegativeReals)
    def cap_const(mdl, i, j):
        aa, bb = min(i, j), max(i, j)
        return mdl.flow[i, j] <= (len(must_nodes) - 1) * mdl.z[aa, bb]
    model.capacity = pyo.Constraint(arc_list, rule=cap_const)
    def bal_const(mdl, k):
        infl = pyo.quicksum(mdl.flow[i, k] for i in nodes if i != k)
        outfl = pyo.quicksum(mdl.flow[k, j] for j in nodes if j != k)
        if k == 0:
            return outfl - infl == len(must_nodes) - 1
        elif k in must_nodes:
            return infl - outfl == 1
        else:
            return infl - outfl == 0
    model.balance = pyo.Constraint(nodes, rule=bal_const)
    def objective_rule(mdl):
        return pyo.quicksum(dist[i][j] * mdl.x[i, j] for (i, j) in edge_list)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}