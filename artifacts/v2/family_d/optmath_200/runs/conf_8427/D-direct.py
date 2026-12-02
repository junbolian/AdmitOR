import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply_p0 = params["supply_p0_origins"]
    supply_p1 = params["supply_p1_origins"]
    demand_p0 = params["demand_p0_dests"]
    demand_p1 = params["demand_p1_dests"]
    cost_p0 = params["cost_p0"]
    cost_p1 = params["cost_p1"]
    capacity = params["capacity"]

    origins = range(6)
    dests = range(6)

    model = pyo.ConcreteModel()

    model.x0 = pyo.Var(origins, dests, domain=pyo.NonNegativeReals)
    model.x1 = pyo.Var(origins, dests, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(
            cost_p0[i][j] * mod.x0[i, j] + cost_p1[i][j] * mod.x1[i, j]
            for i in origins
            for j in dests
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def supply0_rule(mod, i):
        return sum(mod.x0[i, j] for j in dests) == supply_p0[i]

    model.supply0 = pyo.Constraint(origins, rule=supply0_rule)

    def supply1_rule(mod, i):
        return sum(mod.x1[i, j] for j in dests) == supply_p1[i]

    model.supply1 = pyo.Constraint(origins, rule=supply1_rule)

    def demand0_rule(mod, j):
        return sum(mod.x0[i, j] for i in origins) == demand_p0[j]

    model.demand0 = pyo.Constraint(dests, rule=demand0_rule)

    def demand1_rule(mod, j):
        return sum(mod.x1[i, j] for i in origins) == demand_p1[j]

    model.demand1 = pyo.Constraint(dests, rule=demand1_rule)

    def cap_rule(mod, i, j):
        return mod.x0[i, j] + mod.x1[i, j] <= capacity[i][j]

    model.cap = pyo.Constraint(origins, dests, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}