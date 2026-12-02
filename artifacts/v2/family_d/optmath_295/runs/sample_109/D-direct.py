import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    T = [0, 1, 2]
    P = [0, 1, 2, 3, 4]

    base_cost = params["base_cost"]
    per_mw_cost = params["per_mw_cost"]
    startup_cost = params["startup_cost"]
    demand = params["demand"]
    reserve_demand = params["reserve_demand"]
    min_output = params["min_output"]
    max_output = params["max_output"]
    max_generators = params["max_generators"]
    initial_startup_allowance = params["initial_startup_allowance"]

    model.n = pyo.Var(T, P, domain=pyo.NonNegativeIntegers)
    model.s = pyo.Var(T, P, domain=pyo.NonNegativeIntegers)
    model.pwr = pyo.Var(T, P, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(
            base_cost[t] * m.n[t, p]
            + per_mw_cost[t] * m.pwr[t, p]
            + startup_cost[t] * m.s[t, p]
            for t in T for p in P
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(m, p):
        return sum(m.pwr[t, p] for t in T) >= demand[p]
    model.demand_con = pyo.Constraint(P, rule=demand_rule)

    def reserve_rule(m, p):
        return sum(max_output[t] * m.n[t, p] for t in T) >= reserve_demand[p]
    model.reserve_con = pyo.Constraint(P, rule=reserve_rule)

    def min_pwr_rule(m, t, p):
        return m.pwr[t, p] >= min_output[t] * m.n[t, p]
    model.min_pwr_con = pyo.Constraint(T, P, rule=min_pwr_rule)

    def max_pwr_rule(m, t, p):
        return m.pwr[t, p] <= max_output[t] * m.n[t, p]
    model.max_pwr_con = pyo.Constraint(T, P, rule=max_pwr_rule)

    def max_gen_rule(m, t, p):
        return m.n[t, p] <= max_generators[t]
    model.max_gen_con = pyo.Constraint(T, P, rule=max_gen_rule)

    def startup_rule(m, t, p):
        if p == 0:
            return m.n[t, p] <= m.s[t, p] + initial_startup_allowance[t]
        return m.n[t, p] <= m.n[t, p - 1] + m.s[t, p]
    model.startup_con = pyo.Constraint(T, P, rule=startup_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}