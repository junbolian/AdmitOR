import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    distance_matrix = params["distance_matrix"]
    coordinates = params["coordinates"]
    num_nodes = params["num_nodes"]
    n = num_nodes
    nodes = list(range(n))

    model = pyo.ConcreteModel()

    model.x = pyo.Var(nodes, nodes, domain=pyo.Binary)

    def no_loop_rule(m, i):
        return m.x[i, i] == 0
    model.no_loop = pyo.Constraint(nodes, rule=no_loop_rule)

    def leave_rule(m, i):
        return sum(m.x[i, j] for j in nodes if j != i) == 1
    model.leave = pyo.Constraint(nodes, rule=leave_rule)

    def enter_rule(m, j):
        return sum(m.x[i, j] for i in nodes if i != j) == 1
    model.enter = pyo.Constraint(nodes, rule=enter_rule)

    model.u = pyo.Var(nodes, bounds=(0, n - 1))

    def mtz_rule(m, i, j):
        if i == 0 or j == 0 or i == j:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + n * m.x[i, j] <= n - 1
    model.mtz_con = pyo.Constraint(nodes, nodes, rule=mtz_rule)

    model.u[0].fix(0)

    def total_dist(m):
        return sum(distance_matrix[i][j] * m.x[i, j] for i in nodes for j in nodes if i != j)
    model.objective = pyo.Objective(rule=total_dist, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}