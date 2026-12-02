import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    aircraft_availability = params["aircraft_availability"]
    route_demand = params["route_demand"]
    capacity = params["capacity"]
    cost = params["cost"]

    model = pyo.ConcreteModel()
    I = range(6)
    J = range(3)

    model.x = pyo.Var(I, J, domain=pyo.NonNegativeIntegers)

    def avail_rule(mdl, i):
        return sum(mdl.x[i, j] for j in J) <= aircraft_availability[i]
    model.avail = pyo.Constraint(I, rule=avail_rule)

    def demand_rule(mdl, j):
        return sum(capacity[i][j] * mdl.x[i, j] for i in I) >= route_demand[j]
    model.demand = pyo.Constraint(J, rule=demand_rule)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in I for j in J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'failed'}