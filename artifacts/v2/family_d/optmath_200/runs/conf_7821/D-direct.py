import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    periods = [0, 1, 2, 3]

    base0 = params["base_cost_type0"]
    base1 = params["base_cost_type1"]
    var_c = params["var_cost"]
    su0 = params["startup_cost_type0"]
    su1 = params["startup_cost_type1"]
    demand = params["demand"]
    min0 = params["min_output_type0"]
    max0 = params["max_output_type0"]
    min1 = params["min_output_type1"]
    max1 = params["max_output_type1"]
    res_m = params["reserve_margin"]
    max_n0 = params["max_operating_type0"]
    max_n1 = params["max_operating_type1"]
    slack1 = params["type1_initial_slack"]

    model.n0 = pyo.Var(periods, domain=pyo.NonNegativeIntegers, bounds=(0, max_n0))
    model.n1 = pyo.Var(periods, domain=pyo.NonNegativeIntegers, bounds=(0, max_n1))
    model.s0 = pyo.Var(periods, domain=pyo.NonNegativeIntegers)
    model.s1 = pyo.Var(periods, domain=pyo.NonNegativeIntegers)
    model.p0 = pyo.Var(periods, domain=pyo.NonNegativeReals)
    model.p1 = pyo.Var(periods, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            base0 * mdl.n0[t] + base1 * mdl.n1[t]
            + var_c * (mdl.p0[t] + mdl.p1[t])
            + su0 * mdl.s0[t] + su1 * mdl.s1[t]
            for t in periods
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(mdl, t):
        return mdl.p0[t] + mdl.p1[t] >= demand[t]
    model.demand_con = pyo.Constraint(periods, rule=demand_rule)

    def min_p0_rule(mdl, t):
        return mdl.p0[t] >= min0 * mdl.n0[t]
    model.min_p0_con = pyo.Constraint(periods, rule=min_p0_rule)

    def max_p0_rule(mdl, t):
        return mdl.p0[t] <= max0 * mdl.n0[t]
    model.max_p0_con = pyo.Constraint(periods, rule=max_p0_rule)

    def min_p1_rule(mdl, t):
        return mdl.p1[t] >= min1 * mdl.n1[t]
    model.min_p1_con = pyo.Constraint(periods, rule=min_p1_rule)

    def max_p1_rule(mdl, t):
        return mdl.p1[t] <= max1 * mdl.n1[t]
    model.max_p1_con = pyo.Constraint(periods, rule=max_p1_rule)

    def reserve_rule(mdl, t):
        return max0 * mdl.n0[t] + max1 * mdl.n1[t] >= demand[t] * (1 + res_m)
    model.reserve_con = pyo.Constraint(periods, rule=reserve_rule)

    def start0_rule(mdl, t):
        if t == 0:
            return mdl.n0[t] <= mdl.s0[t]
        return mdl.n0[t] <= mdl.n0[t - 1] + mdl.s0[t]
    model.start0_con = pyo.Constraint(periods, rule=start0_rule)

    def start1_rule(mdl, t):
        if t == 0:
            return mdl.n1[t] <= mdl.s1[t] + slack1
        return mdl.n1[t] <= mdl.n1[t - 1] + mdl.s1[t]
    model.start1_con = pyo.Constraint(periods, rule=start1_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}