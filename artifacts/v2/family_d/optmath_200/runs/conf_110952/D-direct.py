import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    I = range(6)
    J = range(5)
    P = range(2)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(I, J, P, domain=pyo.NonNegativeReals)

    def supply_rule(m, i, p):
        return sum(m.x[i, j, p] for j in J) == params["supply"][i][p]
    model.supply_con = pyo.Constraint(I, P, rule=supply_rule)

    def demand_rule(m, j, p):
        return sum(m.x[i, j, p] for i in I) == params["demand"][j][p]
    model.demand_con = pyo.Constraint(J, P, rule=demand_rule)

    def limit_rule(m, i, j):
        return sum(m.x[i, j, p] for p in P) <= params["limit"][i][j]
    model.limit_con = pyo.Constraint(I, J, rule=limit_rule)

    def obj_rule(m):
        return sum(params["cost"][i][j][p] * m.x[i, j, p] for i in I for j in J for p in P)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}