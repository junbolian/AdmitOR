import pyomo.environ as pyo

def solve(params):
    coords = params["coordinates"]
    serv_costs = params["service_costs"]
    dist_mat = params["distance_matrix"]
    req_edges_list = [(0, 3), (0, 4), (1, 4), (2, 3), (2, 5), (3, 4), (4, 5)]
    req_edges = [tuple(sorted(e)) for e in req_edges_list]
    serv = {req_edges[k]: serv_costs[k] for k in range(len(req_edges))}
    nodes = list(range(6))
    all_edges = [(i, j) for i in nodes for j in nodes if i < j]
    req_set = set(req_edges)
    model = pyo.ConcreteModel()
    model.edges = pyo.Set(initialize=all_edges)
    model.x = pyo.Var(model.edges, domain=pyo.NonNegativeIntegers)
    model.z = pyo.Var(nodes, domain=pyo.NonNegativeIntegers)
    model.cover = pyo.ConstraintList()
    for e in req_edges:
        model.cover.add(model.x[e] >= 1)
    def even_rule(m, v):
        return sum(m.x[(i, j)] for (i, j) in all_edges if i == v or j == v) == 2 * m.z[v]
    model.even = pyo.Constraint(nodes, rule=even_rule)
    def obj_rule(m):
        total = 0.0
        for (i, j) in all_edges:
            d = dist_mat[i][j]
            if (i, j) in req_set:
                total += serv[(i, j)] + d * (m.x[(i, j)] - 1)
            else:
                total += d * m.x[(i, j)]
        return total
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    from pyomo.contrib.appsi.solvers.highs import Highs
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}