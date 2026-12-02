import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    coordinates = params["coordinates"]
    route_cost = params["route_cost"]
    route_min_flow = params["route_min_flow"]
    route_max_capacity = params["route_max_capacity"]
    routes = [
        (0, 1), (0, 2), (0, 5), (1, 0), (1, 2), (2, 1), (2, 3),
        (3, 1), (3, 2), (3, 4), (4, 2), (4, 3), (4, 5), (5, 0),
        (5, 2), (5, 3), (5, 4)
    ]
    model = pyo.ConcreteModel()
    model.R = pyo.RangeSet(0, len(routes) - 1)

    def flow_bounds(m, r):
        return (route_min_flow[r], route_max_capacity[r])

    model.flow = pyo.Var(model.R, domain=pyo.NonNegativeReals, bounds=flow_bounds)

    def cost_rule(m):
        return sum(route_cost[r] * m.flow[r] for r in m.R)

    model.obj = pyo.Objective(rule=cost_rule, sense=pyo.minimize)

    def balance_rule(m, n):
        inflow = sum(m.flow[r] for r in m.R if routes[r][1] == n)
        outflow = sum(m.flow[r] for r in m.R if routes[r][0] == n)
        return inflow == outflow

    model.balance = pyo.Constraint(range(6), rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}