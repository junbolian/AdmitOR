import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost_matrix"]
    model = pyo.ConcreteModel()
    drivers = range(5)
    rides = range(5)
    model.x = pyo.Var(drivers, rides, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in drivers for j in rides)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def driver_rule(mdl, i):
        return sum(mdl.x[i, j] for j in rides) == 1

    model.driver_con = pyo.Constraint(drivers, rule=driver_rule)

    def ride_rule(mdl, j):
        return sum(mdl.x[i, j] for i in drivers) == 1

    model.ride_con = pyo.Constraint(rides, rule=ride_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}