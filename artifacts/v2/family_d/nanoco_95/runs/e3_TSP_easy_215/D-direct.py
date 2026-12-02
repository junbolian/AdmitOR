import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    distance_matrix = params["distance_matrix"]
    node0_coords = params["node0_coords"]
    node1_coords = params["node1_coords"]
    node2_coords = params["node2_coords"]
    node3_coords = params["node3_coords"]
    node4_coords = params["node4_coords"]
    node5_coords = params["node5_coords"]
    node6_coords = params["node6_coords"]
    node7_coords = params["node7_coords"]
    node8_coords = params["node8_coords"]

    model = pyo.ConcreteModel()
    N = range(9)
    C = range(1, 9)

    model.x = pyo.Var(N, N, domain=pyo.Binary)
    model.u = pyo.Var(C, domain=pyo.NonNegativeReals, bounds=(1, 8))

    def no_loop_rule(m, i):
        return m.x[i, i] == 0
    model.no_loop = pyo.Constraint(N, rule=no_loop_rule)

    def out_rule(m, i):
        return sum(m.x[i, j] for j in N if j != i) == 1
    model.out_degree = pyo.Constraint(N, rule=out_rule)

    def in_rule(m, i):
        return sum(m.x[j, i] for j in N if j != i) == 1
    model.in_degree = pyo.Constraint(N, rule=in_rule)

    def mtz_rule(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + 8 * m.x[i, j] <= 7
    model.mtz = pyo.Constraint(C, C, rule=mtz_rule)

    def obj_rule(m):
        return sum(distance_matrix[i][j] * m.x[i, j] for i in N for j in N if i != j)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}