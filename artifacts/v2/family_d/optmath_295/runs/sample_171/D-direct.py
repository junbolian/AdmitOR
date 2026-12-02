import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]
    I = range(len(supply))
    J = range(len(demand))
    model = pyo.ConcreteModel()
    model.x = pyo.Var(I, J, domain=pyo.NonNegativeReals)
    def supply_rule(model, i):
        return sum(model.x[i, j] for j in J) == supply[i]
    model.supply_con = pyo.Constraint(I, rule=supply_rule)
    def demand_rule(model, j):
        return sum(model.x[i, j] for i in I) == demand[j]
    model.demand_con = pyo.Constraint(J, rule=demand_rule)
    def cap_rule(model, i, j):
        return model.x[i, j] <= capacity[i][j]
    model.cap_con = pyo.Constraint(I, J, rule=cap_rule)
    def obj_rule(model):
        return sum(cost[i][j] * model.x[i, j] for i in I for j in J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}