import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    demand = params["demand"]
    shipping_cost = params["shipping_cost"]
    capacity = params["capacity"]

    n_fac = len(fixed_cost)
    n_cust = len(demand)

    model = pyo.ConcreteModel()
    model.facilities = pyo.RangeSet(0, n_fac - 1)
    model.customers = pyo.RangeSet(0, n_cust - 1)

    model.open = pyo.Var(model.facilities, domain=pyo.Binary)
    model.ship = pyo.Var(model.facilities, model.customers, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return (
            sum(fixed_cost[i] * m.open[i] for i in m.facilities)
            + sum(shipping_cost[i][j] * m.ship[i, j] for i in m.facilities for j in m.customers)
        )
    model.total_cost = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(m, j):
        return sum(m.ship[i, j] for i in m.facilities) == demand[j]
    model.meet_demand = pyo.Constraint(model.customers, rule=demand_rule)

    def capacity_rule(m, i):
        return sum(m.ship[i, j] for j in m.customers) <= capacity[i] * m.open[i]
    model.respect_capacity = pyo.Constraint(model.facilities, rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}