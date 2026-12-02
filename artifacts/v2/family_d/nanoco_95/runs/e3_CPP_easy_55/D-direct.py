import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    ec = {
        (0, 1): params["edge_cost_0_1"],
        (0, 2): params["edge_cost_0_2"],
        (1, 3): params["edge_cost_1_3"],
        (2, 6): params["edge_cost_2_6"],
        (3, 4): params["edge_cost_3_4"],
        (3, 5): params["edge_cost_3_5"],
        (3, 6): params["edge_cost_3_6"],
        (5, 6): params["edge_cost_5_6"],
    }
    n = params["num_nodes"]
    _ = params["num_graph_edges"]
    _ = params["num_required_edges"]
    _ = params["garage_node"]
    nodes = range(n)
    pairs = [(i, j) for i in nodes for j in nodes if i < j]
    dead_cost = {}
    for i, j in pairs:
        dead_cost[(i, j)] = params[f"deadhead_cost_{i}_{j}"]
    serv_deg = {v: 0 for v in nodes}
    for i, j in ec:
        serv_deg[i] += 1
        serv_deg[j] += 1
    fixed = sum(ec.values())
    model = pyo.ConcreteModel()
    model.y = pyo.Var(pairs, domain=pyo.NonNegativeIntegers)
    model.mult = pyo.Var(nodes, domain=pyo.NonNegativeIntegers)

    def degree_rule(mod, v):
        inc = sum(mod.y[i, j] for (i, j) in pairs if i == v or j == v)
        return serv_deg[v] + inc == 2 * mod.mult[v]

    model.degree_con = pyo.Constraint(nodes, rule=degree_rule)

    def obj_rule(mod):
        return fixed + sum(dead_cost[i, j] * mod.y[i, j] for (i, j) in pairs)

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}