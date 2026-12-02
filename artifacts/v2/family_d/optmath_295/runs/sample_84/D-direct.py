import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_per_unit = params["profit_per_unit"]
    time_per_unit = params["time_per_unit"]
    total_time_available = params["total_time_available"]
    min_production = params["min_production"]
    max_production = params["max_production"]

    model = pyo.ConcreteModel()
    products = range(10)

    model.x = pyo.Var(products, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(profit_per_unit[i] * m.x[i] for i in products)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def time_rule(m):
        return sum(time_per_unit[i] * m.x[i] for i in products) <= total_time_available
    model.time_con = pyo.Constraint(rule=time_rule)

    def min_rule(m, i):
        return m.x[i] >= min_production[i]
    model.min_con = pyo.Constraint(products, rule=min_rule)

    def max_rule(m, i):
        return m.x[i] <= max_production[i]
    model.max_con = pyo.Constraint(products, rule=max_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}