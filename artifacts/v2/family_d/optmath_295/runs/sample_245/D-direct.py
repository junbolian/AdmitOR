import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    R = [0, 1]
    S = [0, 1]
    E = [0, 1, 2, 3, 4, 5]
    demand = {
        (0, 0): params["demand_R0_S0"],
        (0, 1): params["demand_R0_S1"],
        (1, 0): params["demand_R1_S0"],
        (1, 1): params["demand_R1_S1"],
    }
    pref_cost = {
        1: params["pref_cost_emp1"],
        2: params["pref_cost_emp2"],
        3: params["pref_cost_emp3"],
        4: params["pref_cost_emp4"],
    }
    penalty = params["penalty_per_unfulfilled"]
    has_skill = {0: False, 1: True, 2: True, 3: True, 4: True, 5: False}
    avail = {}
    for e in E:
        for s in S:
            if e == 0 or (e == 3 and s == 1):
                avail[e, s] = False
            else:
                avail[e, s] = True
    model.x = pyo.Var(E, R, S, domain=pyo.Binary)
    model.u = pyo.Var(R, S, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        assignment_cost = sum(
            pref_cost.get(e, 0) * mod.x[e, r, s] for e in E for r in R for s in S
        )
        unfulfilled_cost = penalty * sum(mod.u[r, s] for r in R for s in S)
        return assignment_cost + unfulfilled_cost

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(mod, r, s):
        return sum(mod.x[e, r, s] for e in E) + mod.u[r, s] == demand[r, s]

    model.demand_con = pyo.Constraint(R, S, rule=demand_rule)

    def at_most_one_rule(mod, e):
        return sum(mod.x[e, r, s] for r in R for s in S) <= 1

    model.at_most_one_con = pyo.Constraint(E, rule=at_most_one_rule)

    def eligibility_rule(mod, e, r, s):
        if not (has_skill[e] and avail[e, s]):
            return mod.x[e, r, s] == 0
        return pyo.Constraint.Skip

    model.eligibility_con = pyo.Constraint(E, R, S, rule=eligibility_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}