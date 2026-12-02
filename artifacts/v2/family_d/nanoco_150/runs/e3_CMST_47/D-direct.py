import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    coordinates = params["node_coordinates"]
    edge_costs = params["edge_costs"]
    max_branch = params["max_branch_size"]
    n = len(coordinates)
    nodes = range(n)
    non_root = range(1, n)
    M = n - 1
    parent_set = [(i, j) for i in nodes for j in non_root if i != j]
    z_set = [(j, k) for j in non_root for k in non_root if j != k]

    def get_c(a, b):
        return max(edge_costs[a][b], edge_costs[b][a])

    model = pyo.ConcreteModel()
    model.parent = pyo.Var(parent_set, domain=pyo.Binary)
    model.z = pyo.Var(z_set, domain=pyo.NonNegativeReals)
    model.subtree = pyo.Var(non_root, domain=pyo.NonNegativeIntegers, bounds=(1, M))
    model.obj = pyo.Objective(
        expr=sum(get_c(i, j) * model.parent[i, j] for i, j in parent_set),
        sense=pyo.minimize
    )

    def one_parent_rule(mdl, j):
        return sum(mdl.parent[i, j] for i in nodes if i != j) == 1
    model.one_parent = pyo.Constraint(non_root, rule=one_parent_rule)

    def size_rule(mdl, j):
        return mdl.subtree[j] == 1 + sum(mdl.z[j, k] for k in non_root if k != j)
    model.size_def = pyo.Constraint(non_root, rule=size_rule)

    def z_le_s_rule(mdl, j, k):
        return mdl.z[j, k] <= mdl.subtree[k]
    model.z_le_s = pyo.Constraint(z_set, rule=z_le_s_rule)

    def z_le_p_rule(mdl, j, k):
        return mdl.z[j, k] <= M * mdl.parent[j, k]
    model.z_le_p = pyo.Constraint(z_set, rule=z_le_p_rule)

    def z_ge_rule(mdl, j, k):
        return mdl.z[j, k] >= mdl.subtree[k] - M * (1 - mdl.parent[j, k])
    model.z_ge = pyo.Constraint(z_set, rule=z_ge_rule)

    def branch_rule(mdl, j):
        return mdl.subtree[j] <= max_branch + (M - max_branch) * (1 - mdl.parent[0, j])
    model.branch_cap = pyo.Constraint(non_root, rule=branch_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}