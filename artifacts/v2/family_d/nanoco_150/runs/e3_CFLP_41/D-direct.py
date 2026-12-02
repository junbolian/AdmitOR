import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    station_x = params["station_x"]
    station_y = params["station_y"]
    vehicle_x = params["vehicle_x"]
    vehicle_y = params["vehicle_y"]
    installation_cost = params["installation_cost"]
    station_capacity = params["station_capacity"]
    vehicle_demand = params["vehicle_demand"]
    access_cost = params["access_cost"]
    num_stations = params["num_stations"]
    num_vehicles = params["num_vehicles"]

    model = pyo.ConcreteModel()
    model.S = pyo.RangeSet(0, num_stations - 1)
    model.V = pyo.RangeSet(0, num_vehicles - 1)

    model.y = pyo.Var(model.S, domain=pyo.Binary)
    model.x = pyo.Var(model.V, model.S, domain=pyo.Binary)

    def obj_rule(m):
        return (
            sum(installation_cost[s] * m.y[s] for s in m.S)
            + sum(access_cost[v][s] * m.x[v, s] for v in m.V for s in m.S)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(m, v):
        return sum(m.x[v, s] for s in m.S) == 1

    model.assign = pyo.Constraint(model.V, rule=assign_rule)

    def cap_rule(m, s):
        return (
            sum(vehicle_demand[v] * m.x[v, s] for v in m.V)
            <= station_capacity[s] * m.y[s]
        )

    model.cap = pyo.Constraint(model.S, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}