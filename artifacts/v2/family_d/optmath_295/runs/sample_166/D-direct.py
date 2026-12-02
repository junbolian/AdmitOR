import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand = params["demand"]
    profit_margin = params["profit_margin"]

    model = pyo.ConcreteModel()

    S = range(4)
    P = range(2)
    R = range(5)

    model.x = pyo.Var(S, P, R, domain=pyo.NonNegativeReals)

    def demand_rule(m, p, r):
        return sum(m.x[s, p, r] for s in S) == demand[p * 5 + r]

    model.demand_con = pyo.Constraint(P, R, rule=demand_rule)

    def obj_rule(m):
        return sum(
            profit_margin[s][p][r] * m.x[s, p, r]
            for s in S for p in P for r in R
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}