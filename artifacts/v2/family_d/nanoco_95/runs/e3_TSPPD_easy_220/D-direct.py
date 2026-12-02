import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    distance_matrix = params["distance_matrix"]
    coords = params["coords"]
    num_nodes = 7
    nodes = list(range(num_nodes))
    customers = list(range(1, num_nodes))
    pickup_delivery_pairs = [(4, 3), (2, 6), (5, 1)]

    model = pyo.ConcreteModel()
    model.x = pyo.Var(nodes, nodes, within=pyo.Binary)
    model.u = pyo.Var(customers, within=pyo.Reals, bounds=(1, num_nodes - 1))

    def fix_diag_rule(m, i):
        return m.x[i, i] == 0
    model.fix_diag = pyo.Constraint(nodes, rule=fix_diag_rule)

    model.obj = pyo.Objective(
        expr=sum(distance_matrix[i][j] * model.x[i, j] for i in nodes for j in nodes),
        sense=pyo.minimize,
    )

    def out_degree_rule(m, i):
        return sum(m.x[i, j] for j in nodes) == 1
    model.out_degree = pyo.Constraint(nodes, rule=out_degree_rule)

    def in_degree_rule(m, j):
        return sum(m.x[i, j] for i in nodes) == 1
    model.in_degree = pyo.Constraint(nodes, rule=in_degree_rule)

    def mtz_rule(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + (num_nodes - 1) * m.x[i, j] <= num_nodes - 2
    model.mtz = pyo.Constraint(customers, customers, rule=mtz_rule)

    def precedence_rule(m, k):
        p, d = pickup_delivery_pairs[k]
        return m.u[p] <= m.u[d] - 1
    model.precedence = pyo.Constraint(range(len(pickup_delivery_pairs)), rule=precedence_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}