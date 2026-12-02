import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.P = pyo.Set(initialize=[0, 1])
    model.L = pyo.Set(initialize=[0, 1])

    cost = {0: params["cost_plane0"], 1: params["cost_plane1"]}
    cap = {0: params["capacity_plane0"], 1: params["capacity_plane1"]}
    fleet = {0: params["fleet_plane0"], 1: params["fleet_plane1"]}
    max_trips = {0: params["max_trips_plane0"], 1: params["max_trips_plane1"]}
    demand = params["demand_0to1"]

    model.init_idle = pyo.Var(model.P, model.L, within=pyo.NonNegativeIntegers)
    model.remain_idle = pyo.Var(model.P, model.L, within=pyo.NonNegativeIntegers)
    model.dispatch = pyo.Var(model.P, model.L, model.L, within=pyo.NonNegativeIntegers)

    def obj_rule(m):
        return sum(cost[p] * (m.dispatch[p, 0, 1] + m.dispatch[p, 1, 0]) for p in m.P)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(m, p, loc):
        return m.init_idle[p, loc] == m.remain_idle[p, loc] + sum(
            m.dispatch[p, loc, other] for other in m.L if other != loc
        )
    model.balance = pyo.Constraint(model.P, model.L, rule=balance_rule)

    def fleet_rule(m, p):
        return sum(m.init_idle[p, loc] for loc in m.L) <= fleet[p]
    model.fleet_con = pyo.Constraint(model.P, rule=fleet_rule)

    def max_trip_rule(m, p):
        return m.dispatch[p, 0, 1] <= max_trips[p]
    model.max_trip_con = pyo.Constraint(model.P, rule=max_trip_rule)

    def no_return_rule(m, p):
        return m.dispatch[p, 1, 0] == 0
    model.no_return = pyo.Constraint(model.P, rule=no_return_rule)

    def no_self_rule(m, p, loc):
        return m.dispatch[p, loc, loc] == 0
    model.no_self = pyo.Constraint(model.P, model.L, rule=no_self_rule)

    def demand_rule(m):
        return sum(cap[p] * m.dispatch[p, 0, 1] for p in m.P) >= demand
    model.demand_con = pyo.Constraint(rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}