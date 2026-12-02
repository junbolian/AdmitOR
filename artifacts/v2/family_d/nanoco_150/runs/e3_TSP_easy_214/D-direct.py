import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist = params["distance_matrix"]
    _coords = params["node_coordinates"]
    n = params["num_nodes"]

    model = pyo.ConcreteModel()
    model.nodes = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.nodes, model.nodes, domain=pyo.Binary)
    model.u = pyo.Var(model.nodes, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(dist[i][j] * m.x[i, j] for i in m.nodes for j in m.nodes)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def leave_rule(m, i):
        return sum(m.x[i, j] for j in m.nodes if j != i) == 1
    model.leave = pyo.Constraint(model.nodes, rule=leave_rule)

    def enter_rule(m, j):
        return sum(m.x[i, j] for i in m.nodes if i != j) == 1
    model.enter = pyo.Constraint(model.nodes, rule=enter_rule)

    def noself_rule(m, i):
        return m.x[i, i] == 0
    model.noself = pyo.Constraint(model.nodes, rule=noself_rule)

    def mtz_rule(m, i, j):
        if i == 0 or j == 0 or i == j:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + (n - 1) * m.x[i, j] <= n - 2
    model.mtz = pyo.Constraint(model.nodes, model.nodes, rule=mtz_rule)

    def ubound_rule(m, i):
        if i == 0:
            return pyo.Constraint.Skip
        return pyo.inequality(1, m.u[i], n - 1)
    model.ubounds = pyo.Constraint(model.nodes, rule=ubound_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}