import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_nodes = params["num_nodes"]
    depot = params["depot"]
    coords = params["coords"]
    distance_matrix = params["distance_matrix"]
    num_graph_edges = params["num_graph_edges"]
    graph_edges = params["graph_edges"]
    num_required_edges = params["num_required_edges"]
    required_edges = params["required_edges"]
    edge_costs = params["edge_costs"]

    r_deg = [0] * num_nodes
    service_total = 0.0
    for item in edge_costs:
        uu = int(item[0])
        vv = int(item[1])
        cc = float(item[2])
        r_deg[uu] += 1
        r_deg[vv] += 1
        service_total += cc

    model = pyo.ConcreteModel()
    pairs = [(i, j) for i in range(num_nodes) for j in range(i + 1, num_nodes)]
    model.z = pyo.Var(pairs, domain=pyo.NonNegativeIntegers)
    model.slack = pyo.Var(range(num_nodes), domain=pyo.NonNegativeIntegers)

    def parity_constr(mm, v):
        zsum = sum(mm.z[min(ii, v), max(ii, v)] for ii in range(num_nodes) if ii != v)
        parity = r_deg[v] % 2
        return zsum == 2 * mm.slack[v] + parity

    model.parity_con = pyo.Constraint(range(num_nodes), rule=parity_constr)

    def objective_rule(mm):
        dead = sum(distance_matrix[i][j] * mm.z[i, j] for (i, j) in pairs)
        return service_total + dead

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}