import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    ship_limit = params["ship_limit"]
    I = range(len(supply))
    J = range(len(demand))
    model = pyo.ConcreteModel()
    model.x = pyo.Var(I, J, domain=pyo.NonNegativeReals)

    def supply_rule(mdl, i):
        return sum(mdl.x[i, j] for j in J) <= supply[i]
    model.supply_con = pyo.Constraint(I, rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in I) >= demand[j]
    model.demand_con = pyo.Constraint(J, rule=demand_rule)

    def limit_rule(mdl, i, j):
        return mdl.x[i, j] <= ship_limit[i][j]
    model.limit_con = pyo.Constraint(I, J, rule=limit_rule)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in I for j in J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except (ValueError, TypeError):
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}