import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    T = range(params["num_periods"])
    base0 = params["base_cost_type0"]
    base1 = params["base_cost_type1"]
    var0 = params["var_cost_type0"]
    var1 = params["var_cost_type1"]
    su0 = params["startup_cost_type0"]
    su1 = params["startup_cost_type1"]
    max_n0 = params["max_units_type0"]
    max_n1 = params["max_units_type1"]
    demand = params["demand"]
    min0 = params["min_output_type0"]
    max0 = params["max_output_type0"]
    min1 = params["min_output_type1"]
    max1 = params["max_output_type1"]
    reserve = params["reserve_margin"]
    max_s0_p0 = params["max_startup_type0_period0"]
    max_s1_p0 = params["max_startup_type1_period0"]

    model.n0 = pyo.Var(T, domain=pyo.NonNegativeIntegers, bounds=(0, max_n0))
    model.n1 = pyo.Var(T, domain=pyo.NonNegativeIntegers, bounds=(0, max_n1))
    model.s0 = pyo.Var(T, domain=pyo.NonNegativeIntegers)
    model.s1 = pyo.Var(T, domain=pyo.NonNegativeIntegers)
    model.p0 = pyo.Var(T, domain=pyo.NonNegativeReals)
    model.p1 = pyo.Var(T, domain=pyo.NonNegativeReals)

    def total_cost_rule(mdl):
        return sum(
            base0 * mdl.n0[t] + base1 * mdl.n1[t]
            + var0 * mdl.p0[t] + var1 * mdl.p1[t]
            + su0 * mdl.s0[t] + su1 * mdl.s1[t]
            for t in T
        )
    model.total_cost = pyo.Objective(rule=total_cost_rule, sense=pyo.minimize)

    def p0_lb_rule(mdl, t):
        return mdl.p0[t] >= min0 * mdl.n0[t]
    model.p0_lb = pyo.Constraint(T, rule=p0_lb_rule)

    def p0_ub_rule(mdl, t):
        return mdl.p0[t] <= max0 * mdl.n0[t]
    model.p0_ub = pyo.Constraint(T, rule=p0_ub_rule)

    def p1_lb_rule(mdl, t):
        return mdl.p1[t] >= min1 * mdl.n1[t]
    model.p1_lb = pyo.Constraint(T, rule=p1_lb_rule)

    def p1_ub_rule(mdl, t):
        return mdl.p1[t] <= max1 * mdl.n1[t]
    model.p1_ub = pyo.Constraint(T, rule=p1_ub_rule)

    def demand_rule(mdl, t):
        return mdl.p0[t] + mdl.p1[t] >= demand[t]
    model.demand_con = pyo.Constraint(T, rule=demand_rule)

    def reserve_rule(mdl, t):
        return max0 * mdl.n0[t] + max1 * mdl.n1[t] >= demand[t] * (1 + reserve)
    model.reserve_con = pyo.Constraint(T, rule=reserve_rule)

    def s0_link_rule(mdl, t):
        if t == 0:
            return mdl.s0[t] >= mdl.n0[t]
        return mdl.s0[t] >= mdl.n0[t] - mdl.n0[t - 1]
    model.s0_link = pyo.Constraint(T, rule=s0_link_rule)

    def s1_link_rule(mdl, t):
        if t == 0:
            return mdl.s1[t] >= mdl.n1[t]
        return mdl.s1[t] >= mdl.n1[t] - mdl.n1[t - 1]
    model.s1_link = pyo.Constraint(T, rule=s1_link_rule)

    def s0_lim_rule(mdl, t):
        if t == 0:
            return mdl.s0[t] <= max_s0_p0
        return mdl.s0[t] <= mdl.n0[t - 1]
    model.s0_lim = pyo.Constraint(T, rule=s0_lim_rule)

    def s1_lim_rule(mdl, t):
        if t == 0:
            return mdl.s1[t] <= max_s1_p0
        return mdl.s1[t] <= mdl.n1[t - 1]
    model.s1_lim = pyo.Constraint(T, rule=s1_lim_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}