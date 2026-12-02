import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    caps = [params["capacity_0"], params["capacity_1"], params["capacity_2"]]
    costs = [params["cost_0"], params["cost_1"], params["cost_2"]]

    model = pyo.ConcreteModel()
    model.H = pyo.Set(initialize=[0, 1, 2])
    model.A = pyo.Set(initialize=[0, 1, 2, 3])
    model.x = pyo.Var(model.H, model.A, domain=pyo.NonNegativeReals)

    def cap_rule(m, h, a):
        return m.x[h, a] <= caps[h][a]
    model.cap_con = pyo.Constraint(model.H, model.A, rule=cap_rule)

    def supply_rule(m, h):
        return sum(m.x[h, a] for a in m.A) == supply[h]
    model.supply_con = pyo.Constraint(model.H, rule=supply_rule)

    def demand_rule(m, a):
        return sum(m.x[h, a] for h in m.H) == demand[a]
    model.demand_con = pyo.Constraint(model.A, rule=demand_rule)

    def obj_rule(m):
        return sum(costs[h][a] * m.x[h, a] for h in m.H for a in m.A)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}