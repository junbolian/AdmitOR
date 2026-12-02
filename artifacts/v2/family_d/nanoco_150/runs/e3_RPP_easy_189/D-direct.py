import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist = params["distance_matrix"]
    depot = params["depot_node"]
    nodes = list(range(9))
    edges = [(i, j) for i in nodes for j in nodes if i < j]
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    req_edges = [(1, 8), (2, 3), (3, 4), (3, 6), (3, 8), (4, 8), (5, 7), (7, 8)]
    mand = {depot}
    for a, b in req_edges:
        mand.add(a)
        mand.add(b)
    n_flow = len(mand) - 1

    model = pyo.ConcreteModel()
    model.x = pyo.Var(edges, domain=pyo.NonNegativeIntegers)
    model.z = pyo.Var(nodes, domain=pyo.NonNegativeIntegers)
    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    def degree_rule(mdl, k):
        return sum(mdl.x[i, j] for i, j in edges if i == k or j == k) == 2 * mdl.z[k]
    model.con_degree = pyo.Constraint(nodes, rule=degree_rule)

    def req_rule(mdl, i, j):
        return mdl.x[i, j] >= 1
    model.con_req = pyo.Constraint(req_edges, rule=req_rule)

    def flow_cap_rule(mdl, i, j):
        return mdl.flow[i, j] + mdl.flow[j, i] <= 8 * mdl.x[i, j]
    model.con_flowcap = pyo.Constraint(edges, rule=flow_cap_rule)

    def flow_bal_rule(mdl, k):
        inflow = sum(mdl.flow[i, k] for i in nodes if i != k)
        outflow = sum(mdl.flow[k, j] for j in nodes if j != k)
        if k == depot:
            return outflow - inflow == n_flow
        elif k in mand:
            return inflow - outflow == 1
        else:
            return inflow - outflow == 0
    model.con_flowbal = pyo.Constraint(nodes, rule=flow_bal_rule)

    model.objective = pyo.Objective(
        expr=sum(dist[i][j] * model.x[i, j] for i, j in edges),
        sense=pyo.minimize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}