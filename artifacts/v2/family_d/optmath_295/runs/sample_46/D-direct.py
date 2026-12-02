import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    L = range(9)
    OD = range(10)
    od_lines = [
        [0, 3, 4, 5, 6],
        [2, 7, 8],
        [0, 3, 5, 7],
        [8],
        [3, 6, 7, 8],
        [2, 8],
        [1, 5, 7],
        [5],
        [3, 5, 8],
        [3, 5]
    ]

    fixed_cost = params["fixed_cost"]
    operational_cost = params["operational_cost"]
    penalty_cost = params["penalty_cost"]
    demand = params["demand"]
    min_freq = params["min_frequency"]
    max_freq = params["max_frequency"]
    vehicle_limit = params["total_vehicle_limit"]
    veh_per_freq = params["vehicle_usage_per_frequency"]

    model.y = pyo.Var(L, domain=pyo.Binary)
    model.f = pyo.Var(L, domain=pyo.NonNegativeReals)
    model.u = pyo.Var(OD, domain=pyo.NonNegativeReals)

    def obj_expr(m):
        return (
            sum(fixed_cost[l] * m.y[l] for l in L)
            + sum(operational_cost[l] * m.f[l] for l in L)
            + sum(penalty_cost[o] * m.u[o] for o in OD)
        )
    model.obj = pyo.Objective(rule=obj_expr, sense=pyo.minimize)

    def min_freq_rule(m, l):
        return m.f[l] >= min_freq * m.y[l]
    model.min_freq_con = pyo.Constraint(L, rule=min_freq_rule)

    def max_freq_rule(m, l):
        return m.f[l] <= max_freq * m.y[l]
    model.max_freq_con = pyo.Constraint(L, rule=max_freq_rule)

    def vehicle_rule(m):
        return sum(veh_per_freq[l] * m.f[l] for l in L) <= vehicle_limit
    model.vehicle_con = pyo.Constraint(rule=vehicle_rule)

    def demand_rule(m, o):
        return sum(m.f[l] for l in od_lines[o]) + m.u[o] >= demand[o]
    model.demand_con = pyo.Constraint(OD, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}