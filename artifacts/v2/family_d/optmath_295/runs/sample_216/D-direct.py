import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supplies = params["supplies"]
    demands = params["demands"]
    costs = params["costs"]
    n_w = len(supplies)
    n_s = len(demands)

    model = pyo.ConcreteModel()
    model.W = pyo.RangeSet(0, n_w - 1)
    model.S = pyo.RangeSet(0, n_s - 1)
    model.x = pyo.Var(model.W, model.S, domain=pyo.NonNegativeReals)

    def supply_rule(m, i):
        return sum(m.x[i, j] for j in m.S) == supplies[i]
    model.supply_con = pyo.Constraint(model.W, rule=supply_rule)

    def demand_rule(m, j):
        return sum(m.x[i, j] for i in m.W) == demands[j]
    model.demand_con = pyo.Constraint(model.S, rule=demand_rule)

    def obj_rule(m):
        return sum(costs[i][j] * m.x[i, j] for i in m.W for j in m.S)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}