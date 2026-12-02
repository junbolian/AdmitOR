import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    model = pyo.ConcreteModel()

    I = range(len(supply))
    J = range(len(demand))

    model.x = pyo.Var(I, J, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i):
        return sum(mod.x[i, j] for j in J) == supply[i]
    model.supply_con = pyo.Constraint(I, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in I) == demand[j]
    model.demand_con = pyo.Constraint(J, rule=demand_rule)

    def cap_rule(mod, i, j):
        return mod.x[i, j] <= capacity[i][j]
    model.cap_con = pyo.Constraint(I, J, rule=cap_rule)

    def obj_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for i in I for j in J)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}