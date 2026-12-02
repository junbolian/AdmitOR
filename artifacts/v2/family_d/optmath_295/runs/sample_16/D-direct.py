import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]
    model = pyo.ConcreteModel()
    model.origins = pyo.RangeSet(0, 7)
    model.dests = pyo.RangeSet(0, 7)
    def upper_bound(i, j):
        if (i, j) in capacity:
            return capacity[(i, j)]
        return min(supply[i], demand[j])
    model.flow = pyo.Var(model.origins, model.dests, domain=pyo.NonNegativeReals)
    def cap_constraint(m, i, j):
        return m.flow[i, j] <= upper_bound(i, j)
    model.capacity_limit = pyo.Constraint(model.origins, model.dests, rule=cap_constraint)
    def supply_constraint(m, i):
        return sum(m.flow[i, j] for j in m.dests) == supply[i]
    model.supply_limit = pyo.Constraint(model.origins, rule=supply_constraint)
    def demand_constraint(m, j):
        return sum(m.flow[i, j] for i in m.origins) == demand[j]
    model.demand_limit = pyo.Constraint(model.dests, rule=demand_constraint)
    def total_cost(m):
        return sum(cost[i][j] * m.flow[i, j] for i in m.origins for j in m.dests)
    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}