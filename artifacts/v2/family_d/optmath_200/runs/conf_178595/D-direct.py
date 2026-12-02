import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    shipping_cost = params["shipping_cost"]

    model = pyo.ConcreteModel()

    n_fac = len(fixed_cost)
    n_cust = len(demand)
    model.facilities = pyo.RangeSet(0, n_fac - 1)
    model.customers = pyo.RangeSet(0, n_cust - 1)

    model.open = pyo.Var(model.facilities, domain=pyo.Binary)
    model.ship = pyo.Var(model.customers, model.facilities, domain=pyo.NonNegativeReals)

    def demand_rule(mdl, i):
        return sum(mdl.ship[i, j] for j in mdl.facilities) == demand[i]
    model.demand_con = pyo.Constraint(model.customers, rule=demand_rule)

    def capacity_rule(mdl, j):
        return sum(mdl.ship[i, j] for i in mdl.customers) <= capacity[j] * mdl.open[j]
    model.capacity_con = pyo.Constraint(model.facilities, rule=capacity_rule)

    def obj_rule(mdl):
        fixed = sum(fixed_cost[j] * mdl.open[j] for j in mdl.facilities)
        variable = sum(shipping_cost[i][j] * mdl.ship[i, j]
                       for i in mdl.customers for j in mdl.facilities)
        return fixed + variable
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}