def solve(params):
    import pyomo.environ as pyo
    from pyomo.contrib.appsi.solvers.highs import Highs

    node_coordinates = params["node_coordinates"]
    distance_matrix = params["distance_matrix"]
    num_vehicles = params["num_vehicles"]
    num_clinic_nodes = params["num_clinic_nodes"]

    nodes = range(num_clinic_nodes + 1)
    clinics = range(1, num_clinic_nodes + 1)
    vehicles = range(num_vehicles)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(nodes, nodes, vehicles, within=pyo.Binary)
    model.u = pyo.Var(clinics, vehicles, bounds=(1, num_clinic_nodes))

    def obj_rule(m):
        return sum(
            distance_matrix[i][j] * m.x[i, j, k]
            for i in nodes
            for j in nodes
            if i != j
            for k in vehicles
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def flow_rule(m, h, k):
        return sum(m.x[i, h, k] for i in nodes if i != h) == sum(
            m.x[h, j, k] for j in nodes if j != h
        )

    model.flow_con = pyo.Constraint(clinics, vehicles, rule=flow_rule)

    def visit_rule(m, j):
        return (
            sum(m.x[i, j, k] for i in nodes if i != j for k in vehicles) == 1
        )

    model.visit_con = pyo.Constraint(clinics, rule=visit_rule)

    def depart_rule(m, k):
        return sum(m.x[0, j, k] for j in clinics) == 1

    model.depart_con = pyo.Constraint(vehicles, rule=depart_rule)

    def mtz_rule(m, i, j, k):
        if i == j:
            return pyo.Constraint.Skip
        return (
            m.u[i, k] - m.u[j, k] + num_clinic_nodes * m.x[i, j, k]
            <= num_clinic_nodes - 1
        )

    model.mtz_con = pyo.Constraint(clinics, clinics, vehicles, rule=mtz_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}