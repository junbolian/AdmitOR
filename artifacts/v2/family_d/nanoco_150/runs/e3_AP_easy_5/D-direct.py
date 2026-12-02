import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    n = 6
    model = pyo.ConcreteModel()
    model.trucks = pyo.RangeSet(0, n - 1)
    model.routes = pyo.RangeSet(0, n - 1)
    model.assign = pyo.Var(model.trucks, model.routes, domain=pyo.Binary)

    def total_cost(mdl):
        return sum(cost_matrix[i][j] * mdl.assign[i, j] for i in mdl.trucks for j in mdl.routes)
    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def one_route_per_truck(mdl, i):
        return sum(mdl.assign[i, j] for j in mdl.routes) == 1
    model.truck_assign = pyo.Constraint(model.trucks, rule=one_route_per_truck)

    def one_truck_per_route(mdl, j):
        return sum(mdl.assign[i, j] for i in mdl.trucks) == 1
    model.route_assign = pyo.Constraint(model.routes, rule=one_truck_per_route)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}