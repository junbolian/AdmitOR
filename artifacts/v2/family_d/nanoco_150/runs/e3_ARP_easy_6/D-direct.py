import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist_matrix = params["distance_matrix"]
    x_coords = params["junction_coords_x"]
    y_coords = params["junction_coords_y"]
    num_j = params["num_junctions"]
    num_req_seg = params["num_required_segments"]
    depot_j = params["depot_junction"]
    req_segs = params["required_segments"]

    model = pyo.ConcreteModel()
    nodes = range(num_j)
    edges = [(i, j) for i in nodes for j in nodes if i < j]

    req_set = set()
    for seg in req_segs:
        a, b = int(seg[0]), int(seg[1])
        if a > b:
            a, b = b, a
        req_set.add((a, b))

    model.x = pyo.Var(edges, domain=pyo.NonNegativeIntegers)
    model.z = pyo.Var(nodes, domain=pyo.NonNegativeIntegers)

    def degree_even(mod, k):
        return sum(mod.x[i, j] for i, j in edges if i == k or j == k) == 2 * mod.z[k]

    model.even_degree = pyo.Constraint(nodes, rule=degree_even)

    model.cover_req = pyo.ConstraintList()
    for i, j in req_set:
        model.cover_req.add(model.x[i, j] >= 1)

    def total_dist(mod):
        return sum(dist_matrix[i][j] * mod.x[i, j] for i, j in edges)

    model.objective = pyo.Objective(rule=total_dist, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}