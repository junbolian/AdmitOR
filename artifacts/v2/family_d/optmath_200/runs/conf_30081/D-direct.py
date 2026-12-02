import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    resource_consumption = params["resource_consumption"]
    resource_capacity = params["resource_capacity"]
    production_capacity = params["production_capacity"]
    n = len(profit)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(profit[i] * m.x[i] for i in m.I)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def resource_rule(m):
        return sum(resource_consumption[i] * m.x[i] for i in m.I) <= resource_capacity
    model.resource_con = pyo.Constraint(rule=resource_rule)

    def cap_rule(m, i):
        return m.x[i] <= production_capacity[i]
    model.cap_con = pyo.Constraint(model.I, rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'solver failed'}