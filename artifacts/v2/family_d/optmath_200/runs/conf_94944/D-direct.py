import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    link_capacity = params["link_capacity"]

    model = pyo.ConcreteModel()

    W = range(5)
    S = range(6)
    P = range(2)

    model.x = pyo.Var(W, S, P, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(cost[p][w][s] * m.x[w, s, p] for w in W for s in S for p in P)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def supply_rule(m, w, p):
        return sum(m.x[w, s, p] for s in S) <= supply[w][p]

    model.supply_con = pyo.Constraint(W, P, rule=supply_rule)

    def demand_rule(m, s, p):
        return sum(m.x[w, s, p] for w in W) >= demand[s][p]

    model.demand_con = pyo.Constraint(S, P, rule=demand_rule)

    def cap_rule(m, w, s):
        return sum(m.x[w, s, p] for p in P) <= link_capacity[w][s]

    model.cap_con = pyo.Constraint(W, S, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}