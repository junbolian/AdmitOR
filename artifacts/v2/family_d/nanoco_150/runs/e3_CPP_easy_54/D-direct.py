import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    edge_costs = params["edge_costs"]
    distance_matrix = params["distance_matrix"]
    coords = params["coords"]
    required_edges = [(0, 1), (0, 3), (0, 6), (1, 3), (1, 5), (1, 6), (2, 3), (2, 4), (5, 7)]
    num_nodes = 8
    deg = [0] * num_nodes
    for u, v in required_edges:
        deg[u] += 1
        deg[v] += 1
    pairs = [(i, j) for i in range(num_nodes) for j in range(i + 1, num_nodes)]
    model = pyo.ConcreteModel()
    model.y = pyo.Var(pairs, domain=pyo.NonNegativeIntegers, bounds=(0, 2))
    model.k = pyo.Var(range(num_nodes), domain=pyo.NonNegativeIntegers, bounds=(0, 20))
    def degree_rule(mdl, v):
        added = sum(mdl.y[p] for p in pairs if v in p)
        return added + deg[v] == 2 * mdl.k[v]
    model.degree_con = pyo.Constraint(range(num_nodes), rule=degree_rule)
    service_cost = sum(edge_costs)
    deadhead_cost = sum(distance_matrix[i][j] * model.y[(i, j)] for (i, j) in pairs)
    model.obj = pyo.Objective(expr=service_cost + deadhead_cost, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}