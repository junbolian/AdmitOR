import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    costs = params["costs"]
    n = len(costs)
    model = pyo.ConcreteModel()
    model.drivers = pyo.RangeSet(0, n - 1)
    model.routes = pyo.RangeSet(0, n - 1)
    model.assign = pyo.Var(model.drivers, model.routes, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(costs[i][j] * mdl.assign[i, j] for i in mdl.drivers for j in mdl.routes)

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def one_route_per_driver(mdl, i):
        return sum(mdl.assign[i, j] for j in mdl.routes) == 1

    model.driver_assign = pyo.Constraint(model.drivers, rule=one_route_per_driver)

    def one_driver_per_route(mdl, j):
        return sum(mdl.assign[i, j] for i in mdl.drivers) == 1

    model.route_assign = pyo.Constraint(model.routes, rule=one_driver_per_route)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}