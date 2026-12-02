import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.P = pyo.Set(initialize=[0, 1])
    model.L = pyo.Set(initialize=[0, 1])

    cap = {0: params["plane0_capacity"], 1: params["plane1_capacity"]}
    trip_cost = {0: params["plane0_trip_cost"], 1: params["plane1_trip_cost"]}
    same_cost = {0: params["plane0_same_loc_cost"], 1: params["plane1_same_loc_cost"]}
    init_total = {0: params["initial_idle_plane0"], 1: params["initial_idle_plane1"]}
    max_idle = {0: params["max_idle_plane0"], 1: params["max_idle_plane1"]}
    max_trip = {0: params["max_trips_plane0_1to0"], 1: params["max_trips_plane1_1to0"]}
    demand = params["demand_1_to_0"]

    model.trips = pyo.Var(model.P, model.L, model.L, domain=pyo.NonNegativeIntegers)
    model.start_idle = pyo.Var(model.P, model.L, domain=pyo.NonNegativeIntegers)
    model.end_idle = pyo.Var(model.P, model.L, domain=pyo.NonNegativeIntegers)

    def cost_rule(mdl):
        return sum(
            (trip_cost[p] if i != j else same_cost[p]) * mdl.trips[p, i, j]
            for p in mdl.P for i in mdl.L for j in mdl.L
        )
    model.total_cost = pyo.Objective(rule=cost_rule, sense=pyo.minimize)

    def init_rule(mdl, p):
        return sum(mdl.start_idle[p, i] for i in mdl.L) == init_total[p]
    model.total_initial = pyo.Constraint(model.P, rule=init_rule)

    def avail_rule(mdl, p, i):
        return sum(mdl.trips[p, i, j] for j in mdl.L) <= mdl.start_idle[p, i]
    model.plane_avail = pyo.Constraint(model.P, model.L, rule=avail_rule)

    def balance_rule(mdl, p, i):
        outgoing = sum(mdl.trips[p, i, j] for j in mdl.L)
        incoming = sum(mdl.trips[p, k, i] for k in mdl.L)
        return mdl.end_idle[p, i] == mdl.start_idle[p, i] - outgoing + incoming
    model.flow_balance = pyo.Constraint(model.P, model.L, rule=balance_rule)

    def idle_limit_rule(mdl, p):
        return sum(mdl.end_idle[p, i] for i in mdl.L) <= max_idle[p]
    model.idle_limit = pyo.Constraint(model.P, rule=idle_limit_rule)

    def forbid_rule(mdl, p):
        return mdl.trips[p, 0, 1] == 0
    model.forbid_0_to_1 = pyo.Constraint(model.P, rule=forbid_rule)

    def max_trip_rule(mdl, p):
        return mdl.trips[p, 1, 0] <= max_trip[p]
    model.limit_1_to_0 = pyo.Constraint(model.P, rule=max_trip_rule)

    def demand_rule(mdl):
        return sum(cap[p] * mdl.trips[p, 1, 0] for p in mdl.P) >= demand
    model.meet_demand = pyo.Constraint(rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}