import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.periods = pyo.RangeSet(0, 4)
    model.types = pyo.Set(initialize=[0, 1])

    base_costs = {0: params["base_cost_type0"], 1: params["base_cost_type1"]}
    power_costs = {0: params["power_cost_type0"], 1: params["power_cost_type1"]}
    startup_costs = {0: params["startup_cost_type0"], 1: params["startup_cost_type1"]}
    min_outputs = {0: params["min_output_type0"], 1: params["min_output_type1"]}
    max_outputs = {0: params["max_output_type0"], 1: params["max_output_type1"]}
    demands = params["demand"]
    reserve_margin = params["reserve_margin"]
    max_active = params["max_active_per_type"]
    max_startup_first = {
        0: params["max_startups_first_period_type0"],
        1: params["max_startups_first_period_type1"],
    }

    model.n_active = pyo.Var(model.types, model.periods, within=pyo.NonNegativeIntegers)
    model.startup = pyo.Var(model.types, model.periods, within=pyo.NonNegativeIntegers)
    model.power = pyo.Var(model.types, model.periods, within=pyo.NonNegativeReals)

    def total_cost(mdl):
        return sum(
            base_costs[t] * mdl.n_active[t, p]
            + power_costs[t] * mdl.power[t, p]
            + startup_costs[t] * mdl.startup[t, p]
            for t in mdl.types
            for p in mdl.periods
        )

    model.total_cost = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def meet_demand(mdl, p):
        return sum(mdl.power[t, p] for t in mdl.types) >= demands[p]

    model.meet_demand = pyo.Constraint(model.periods, rule=meet_demand)

    def power_min(mdl, t, p):
        return mdl.power[t, p] >= min_outputs[t] * mdl.n_active[t, p]

    model.power_min = pyo.Constraint(model.types, model.periods, rule=power_min)

    def power_max(mdl, t, p):
        return mdl.power[t, p] <= max_outputs[t] * mdl.n_active[t, p]

    model.power_max = pyo.Constraint(model.types, model.periods, rule=power_max)

    def reserve_req(mdl, p):
        return (
            sum(max_outputs[t] * mdl.n_active[t, p] for t in mdl.types)
            >= demands[p] * (1 + reserve_margin)
        )

    model.reserve_req = pyo.Constraint(model.periods, rule=reserve_req)

    def active_limit(mdl, t, p):
        return mdl.n_active[t, p] <= max_active

    model.active_limit = pyo.Constraint(model.types, model.periods, rule=active_limit)

    def startup_limit_first(mdl, t):
        return mdl.startup[t, 0] <= max_startup_first[t]

    model.startup_limit_first = pyo.Constraint(model.types, rule=startup_limit_first)

    def active_from_startup_first(mdl, t):
        return mdl.n_active[t, 0] <= mdl.startup[t, 0]

    model.active_from_startup_first = pyo.Constraint(model.types, rule=active_from_startup_first)

    def active_transition(mdl, t, p):
        if p == 0:
            return pyo.Constraint.Skip
        return mdl.n_active[t, p] <= mdl.n_active[t, p - 1] + mdl.startup[t, p]

    model.active_transition = pyo.Constraint(model.types, model.periods, rule=active_transition)

    def startup_limit_subsequent(mdl, t, p):
        if p == 0:
            return pyo.Constraint.Skip
        return mdl.startup[t, p] <= mdl.n_active[t, p] - mdl.n_active[t, p - 1]

    model.startup_limit_subsequent = pyo.Constraint(
        model.types, model.periods, rule=startup_limit_subsequent
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}