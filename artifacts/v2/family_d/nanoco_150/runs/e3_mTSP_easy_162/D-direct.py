import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_vehicles = params["num_vehicles"]
    num_customers = params["num_customers"]
    _ = params["depot_x"]
    _ = params["depot_y"]
    _ = params["coord_x"]
    _ = params["coord_y"]
    distance_matrix = params["distance_matrix"]

    model = pyo.ConcreteModel()
    nodes = range(num_customers + 1)
    customers = range(1, num_customers + 1)

    model.x = pyo.Var(nodes, nodes, domain=pyo.Binary)
    model.u = pyo.Var(customers, domain=pyo.NonNegativeReals, bounds=(1, num_customers))

    def obj_rule(m):
        return sum(distance_matrix[i][j] * m.x[i, j] for i in nodes for j in nodes if i != j)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def no_loop_rule(m, i):
        return m.x[i, i] == 0
    model.no_loop = pyo.Constraint(nodes, rule=no_loop_rule)

    def leave_customer_rule(m, i):
        return sum(m.x[i, j] for j in nodes if j != i) == 1
    model.leave_customer = pyo.Constraint(customers, rule=leave_customer_rule)

    def enter_customer_rule(m, j):
        return sum(m.x[i, j] for i in nodes if i != j) == 1
    model.enter_customer = pyo.Constraint(customers, rule=enter_customer_rule)

    def leave_depot_rule(m):
        return sum(m.x[0, j] for j in customers) == num_vehicles
    model.leave_depot = pyo.Constraint(rule=leave_depot_rule)

    def enter_depot_rule(m):
        return sum(m.x[i, 0] for i in customers) == num_vehicles
    model.enter_depot = pyo.Constraint(rule=enter_depot_rule)

    def mtz_rule(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + num_customers * m.x[i, j] <= num_customers - 1
    model.mtz = pyo.Constraint(customers, customers, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}