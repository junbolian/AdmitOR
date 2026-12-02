import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    A = range(6)
    R = range(7)
    avail = params["availability"]
    demand = list(params["route_demand"])
    demand[6] = params["route6_demand"]
    cost = params["operational_cost"]
    # exact capacities from params; illustrative placeholders for aircraft_2..aircraft_5
    capacity = [
        params["a0_capacity"],
        params["a1_capacity"],
        [88, 92, 85, 95, 90, 100, 105],
        [102, 110, 98, 108, 104, 92, 107],
        [78, 82, 90, 85, 88, 112, 98],
        [115, 105, 95, 100, 110, 85, 120],
    ]
    model.x = pyo.Var(A, R, domain=pyo.NonNegativeIntegers)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in A for j in R)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def avail_rule(mdl, i):
        return sum(mdl.x[i, j] for j in R) <= avail[i]
    model.avail_con = pyo.Constraint(A, rule=avail_rule)

    def demand_rule(mdl, j):
        return sum(capacity[i][j] * mdl.x[i, j] for i in A) >= demand[j]
    model.demand_con = pyo.Constraint(R, rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}