import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_setup_cost = params["fixed_setup_cost"]
    latency_matrix = params["latency_matrix"]
    user_coordinates = params["user_coordinates"]
    location_coordinates = params["location_coordinates"]
    num_end_users = params["num_end_users"]
    num_locations = params["num_locations"]

    model = pyo.ConcreteModel()
    model.users = pyo.RangeSet(0, num_end_users - 1)
    model.locations = pyo.RangeSet(0, num_locations - 1)

    model.y = pyo.Var(model.locations, domain=pyo.Binary)
    model.x = pyo.Var(model.users, model.locations, domain=pyo.Binary)

    def total_cost(m):
        setup = sum(fixed_setup_cost[j] * m.y[j] for j in m.locations)
        lat = sum(latency_matrix[i][j] * m.x[i, j] for i in m.users for j in m.locations)
        return setup + lat

    model.objective = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def serve_once(m, i):
        return sum(m.x[i, j] for j in m.locations) == 1

    model.serve = pyo.Constraint(model.users, rule=serve_once)

    def link_open(m, i, j):
        return m.x[i, j] <= m.y[j]

    model.link = pyo.Constraint(model.users, model.locations, rule=link_open)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}