import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    coordinates = params["coordinates"]
    distance_matrix = params["distance_matrix"]
    num_vehicles = params["num_vehicles"]
    num_nodes = params["num_nodes"]
    num_collection_points = params["num_collection_points"]

    model = pyo.ConcreteModel()
    model.V = pyo.RangeSet(0, num_vehicles - 1)
    model.N = pyo.RangeSet(0, num_nodes - 1)
    model.C = pyo.RangeSet(1, num_collection_points)

    model.x = pyo.Var(model.N, model.N, model.V, domain=pyo.Binary)
    nc = num_collection_points
    model.u = pyo.Var(model.C, model.V, domain=pyo.NonNegativeReals, bounds=(1, nc))

    def no_loop_rule(m, i, v):
        return m.x[i, i, v] == 0
    model.no_loop = pyo.Constraint(model.N, model.V, rule=no_loop_rule)

    def visit_once_rule(m, i):
        return sum(m.x[j, i, v] for j in m.N for v in m.V) == 1
    model.visit_once = pyo.Constraint(model.C, rule=visit_once_rule)

    def flow_rule(m, i, v):
        return (sum(m.x[j, i, v] for j in m.N) ==
                sum(m.x[i, j, v] for j in m.N))
    model.flow_balance = pyo.Constraint(model.C, model.V, rule=flow_rule)

    def depart_rule(m, v):
        return sum(m.x[0, j, v] for j in m.C) <= 1
    model.depart = pyo.Constraint(model.V, rule=depart_rule)

    def return_rule(m, v):
        return (sum(m.x[i, 0, v] for i in m.C) ==
                sum(m.x[0, j, v] for j in m.C))
    model.return_to_depot = pyo.Constraint(model.V, rule=return_rule)

    def mtz_rule(m, i, j, v):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[i, v] - m.u[j, v] + nc * m.x[i, j, v] <= nc - 1
    model.mtz = pyo.Constraint(model.C, model.C, model.V, rule=mtz_rule)

    def objective_rule(m):
        return sum(distance_matrix[i][j] * m.x[i, j, v]
                   for i in m.N for j in m.N for v in m.V)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}