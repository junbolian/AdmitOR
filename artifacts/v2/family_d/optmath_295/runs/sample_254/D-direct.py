import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    limit = params["limit"]

    n_fac = len(supply)
    n_cen = len(demand)

    model = pyo.ConcreteModel()
    model.facilities = pyo.RangeSet(0, n_fac - 1)
    model.centers = pyo.RangeSet(0, n_cen - 1)

    model.x = pyo.Var(model.facilities, model.centers, domain=pyo.NonNegativeReals)

    def supply_rule(m, i):
        return sum(m.x[i, j] for j in m.centers) <= supply[i]
    model.supply_con = pyo.Constraint(model.facilities, rule=supply_rule)

    def demand_rule(m, j):
        return sum(m.x[i, j] for i in m.facilities) == demand[j]
    model.demand_con = pyo.Constraint(model.centers, rule=demand_rule)

    def limit_rule(m, i, j):
        return m.x[i, j] <= limit[i][j]
    model.limit_con = pyo.Constraint(model.facilities, model.centers, rule=limit_rule)

    def obj_rule(m):
        return sum(cost[i][j] * m.x[i, j] for i in m.facilities for j in m.centers)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}