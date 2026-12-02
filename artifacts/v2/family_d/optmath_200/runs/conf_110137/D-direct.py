import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    time_per_unit = params["time_per_unit"]
    time_capacity = params["time_capacity"]
    min_production = params["min_production"]
    max_production = params["max_production"]

    n = len(profit)
    model = pyo.ConcreteModel()
    model.products = pyo.RangeSet(0, n - 1)

    def var_bounds(mdl, i):
        return (min_production[i], max_production[i])

    model.x = pyo.Var(model.products, bounds=var_bounds)

    def obj_rule(mdl):
        return sum(profit[i] * mdl.x[i] for i in mdl.products)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def time_rule(mdl):
        return sum(time_per_unit[i] * mdl.x[i] for i in mdl.products) <= time_capacity

    model.time_capacity_con = pyo.Constraint(rule=time_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}