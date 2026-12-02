import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_margin = params["profit_margin"]
    time_per_unit = params["time_per_unit"]
    capacity_hours = params["capacity_hours"]
    min_production = params["min_production"]
    max_production = params["max_production"]

    model = pyo.ConcreteModel()
    model.products = pyo.RangeSet(0, 11)

    model.qty = pyo.Var(model.products, domain=pyo.NonNegativeReals)

    for i in model.products:
        model.qty[i].setlb(min_production[i])
        model.qty[i].setub(max_production[i])

    def profit_rule(mdl):
        return sum(profit_margin[i] * mdl.qty[i] for i in mdl.products)

    model.total_profit = pyo.Objective(rule=profit_rule, sense=pyo.maximize)

    def capacity_rule(mdl):
        return sum(time_per_unit[i] * mdl.qty[i] for i in mdl.products) <= capacity_hours

    model.capacity_limit = pyo.Constraint(rule=capacity_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_profit))
    except Exception:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}