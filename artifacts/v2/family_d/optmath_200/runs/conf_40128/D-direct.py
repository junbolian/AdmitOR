import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    stage_capacity = params["stage_capacity"]
    stage_time = params["stage_time"]
    min_production = params["min_production"]
    max_demand = params["max_demand"]

    n_products = 6
    n_stages = 11

    model = pyo.ConcreteModel()
    model.products = pyo.RangeSet(0, n_products - 1)
    model.stages = pyo.RangeSet(0, n_stages - 1)

    model.x = pyo.Var(model.products, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(profit[p] * m.x[p] for p in m.products)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def capacity_rule(m, s):
        return sum(stage_time[s][p] * m.x[p] for p in m.products) <= stage_capacity[s]
    model.capacity = pyo.Constraint(model.stages, rule=capacity_rule)

    def min_rule(m, p):
        return m.x[p] >= min_production[p]
    model.min_prod = pyo.Constraint(model.products, rule=min_rule)

    def max_rule(m, p):
        return m.x[p] <= max_demand[p]
    model.max_dem = pyo.Constraint(model.products, rule=max_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}