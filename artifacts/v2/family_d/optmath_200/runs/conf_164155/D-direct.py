import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n_items = len(params["profit"])
    items = range(n_items)

    model.x = pyo.Var(items, domain=pyo.NonNegativeReals)

    def profit_rule(mdl):
        return sum(params["profit"][i] * mdl.x[i] for i in items)
    model.profit_obj = pyo.Objective(rule=profit_rule, sense=pyo.maximize)

    def resource_rule(mdl):
        return sum(params["resource_coeff"][i] * mdl.x[i] for i in items) <= params["resource_budget"]
    model.resource_limit = pyo.Constraint(rule=resource_rule)

    def capacity_rule(mdl, i):
        return mdl.x[i] <= params["capacity"][i]
    model.capacity_limit = pyo.Constraint(items, rule=capacity_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.profit_obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}