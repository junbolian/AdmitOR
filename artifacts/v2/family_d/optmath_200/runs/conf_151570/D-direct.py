import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    stage_capacity = params["stage_capacity"]
    stage_time = params["stage_time"]
    min_production = params["min_production"]
    demand_limit = params["demand_limit"]

    n_products = len(profit)
    n_stages = len(stage_capacity)

    model = pyo.ConcreteModel()
    model.products = pyo.RangeSet(0, n_products - 1)
    model.stages = pyo.RangeSet(0, n_stages - 1)

    model.produce = pyo.Var(model.products, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(profit[p] * mod.produce[p] for p in mod.products)
    model.total_profit = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def capacity_rule(mod, s):
        return sum(stage_time[s][p] * mod.produce[p] for p in mod.products) <= stage_capacity[s]
    model.stage_limit = pyo.Constraint(model.stages, rule=capacity_rule)

    def min_rule(mod, p):
        return mod.produce[p] >= min_production[p]
    model.min_commit = pyo.Constraint(model.products, rule=min_rule)

    def max_rule(mod, p):
        return mod.produce[p] <= demand_limit[p]
    model.demand_cap = pyo.Constraint(model.products, rule=max_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_profit))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}