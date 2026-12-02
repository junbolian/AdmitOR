import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = int(params["num_nodes"])
    max_degree = params["max_degree"]
    cost_flat = params["cost_matrix"]
    cost = [[float(cost_flat[i * n + j]) for j in range(n)] for i in range(n)]

    model = pyo.ConcreteModel()
    edge_list = [(i, j) for i in range(n) for j in range(i + 1, n)]
    model.edges = pyo.Set(initialize=edge_list, dimen=2)
    model.x = pyo.Var(model.edges, domain=pyo.Binary)
    model.f = pyo.Var(model.edges, domain=pyo.Reals)

    def obj_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for (i, j) in edge_list)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def num_edges_rule(mod):
        return sum(mod.x[i, j] for (i, j) in edge_list) == n - 1
    model.num_edges = pyo.Constraint(rule=num_edges_rule)

    def degree_rule(mod, v):
        return sum(mod.x[i, j] for (i, j) in edge_list if i == v or j == v) <= max_degree
    model.degree_con = pyo.Constraint(range(n), rule=degree_rule)

    M = n - 1
    def cap_upper_rule(mod, i, j):
        return mod.f[i, j] <= M * mod.x[i, j]
    model.cap_upper = pyo.Constraint(model.edges, rule=cap_upper_rule)

    def cap_lower_rule(mod, i, j):
        return mod.f[i, j] >= -M * mod.x[i, j]
    model.cap_lower = pyo.Constraint(model.edges, rule=cap_lower_rule)

    def balance_rule(mod, v):
        net_out = sum(mod.f[v, j] for j in range(v + 1, n)) + sum(-mod.f[i, v] for i in range(v))
        if v == 0:
            return net_out == n - 1
        else:
            return net_out == -1
    model.balance = pyo.Constraint(range(n), rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}