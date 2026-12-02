import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_nodes = int(params["num_nodes"])
    num_hospitals = int(params["num_hospitals"])
    nodes = list(range(num_nodes))
    hospitals = list(range(1, num_hospitals + 1))
    travel = [params[f"travel_time_{i}"] for i in nodes]
    a = [params[f"window_{i}_start"] for i in nodes]
    b = [params[f"window_{i}_end"] for i in nodes]
    horizon = params["horizon"]
    service = params["service_time"]
    max_travel = max(travel[i][j] for i in nodes for j in nodes)
    min_a = min(a)
    ub = max(max(b), horizon)
    big_M = ub - min_a + max_travel + service + 1

    model = pyo.ConcreteModel()
    model.x = pyo.Var(nodes, nodes, domain=pyo.Binary)
    model.t = pyo.Var(hospitals, bounds=lambda m, i: (a[i], b[i]))
    model.start_t = pyo.Var(bounds=(a[0], ub))
    model.end_t = pyo.Var(bounds=(a[0], min(b[0], horizon)))

    def diag_rule(m, i):
        return m.x[i, i] == 0
    model.diag = pyo.Constraint(nodes, rule=diag_rule)

    def out_degree_rule(m, i):
        return sum(m.x[i, j] for j in nodes if j != i) == 1
    model.out_degree = pyo.Constraint(nodes, rule=out_degree_rule)

    def in_degree_rule(m, j):
        return sum(m.x[i, j] for i in nodes if i != j) == 1
    model.in_degree = pyo.Constraint(nodes, rule=in_degree_rule)

    def depot_to_hospital_rule(m, j):
        return m.t[j] >= m.start_t + service + travel[0][j] - big_M * (1 - m.x[0, j])
    model.depot_to_hospital = pyo.Constraint(hospitals, rule=depot_to_hospital_rule)

    def hospital_to_hospital_rule(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.t[j] >= m.t[i] + service + travel[i][j] - big_M * (1 - m.x[i, j])
    model.hospital_to_hospital = pyo.Constraint(hospitals, hospitals, rule=hospital_to_hospital_rule)

    def hospital_to_depot_rule(m, i):
        return m.end_t >= m.t[i] + service + travel[i][0] - big_M * (1 - m.x[i, 0])
    model.hospital_to_depot = pyo.Constraint(hospitals, rule=hospital_to_depot_rule)

    def objective_rule(m):
        return sum(travel[i][j] * m.x[i, j] for i in nodes for j in nodes if i != j)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}