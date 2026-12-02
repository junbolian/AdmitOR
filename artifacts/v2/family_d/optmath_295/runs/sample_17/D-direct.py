import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand = params["demand"]
    pattern_usage_limit = params["pattern_usage_limit"]
    pattern_yield = params["pattern_yield"]
    n_patterns = len(pattern_usage_limit)
    n_widths = len(demand)
    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, n_patterns - 1)
    model.W = pyo.RangeSet(0, n_widths - 1)
    model.x = pyo.Var(model.P, domain=pyo.NonNegativeIntegers)

    def obj_rule(mdl):
        return sum(mdl.x[p] for p in mdl.P)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(mdl, w):
        return sum(pattern_yield[p][w] * mdl.x[p] for p in mdl.P) >= demand[w]

    model.demand_con = pyo.Constraint(model.W, rule=demand_rule)

    def limit_rule(mdl, p):
        return mdl.x[p] <= pattern_usage_limit[p]

    model.limit_con = pyo.Constraint(model.P, rule=limit_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}