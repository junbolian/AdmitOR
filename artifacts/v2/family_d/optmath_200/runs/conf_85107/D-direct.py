import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    cap = params["cap"]

    model = pyo.ConcreteModel()
    I = range(7)
    J = range(7)
    P = range(2)

    model.x = pyo.Var(I, J, P, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i, p):
        return sum(mod.x[i, j, p] for j in J) == supply[i][p]
    model.supply_con = pyo.Constraint(I, P, rule=supply_rule)

    def demand_rule(mod, j, p):
        return sum(mod.x[i, j, p] for i in I) == demand[j][p]
    model.demand_con = pyo.Constraint(J, P, rule=demand_rule)

    def cap_rule(mod, i, j):
        return sum(mod.x[i, j, p] for p in P) <= cap[i][j]
    model.cap_con = pyo.Constraint(I, J, rule=cap_rule)

    def obj_rule(mod):
        return sum(cost[i][j][p] * mod.x[i, j, p] for i in I for j in J for p in P)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}