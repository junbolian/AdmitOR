import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_margins = params["profit_margins"]
    resource_capacities = params["resource_capacities"]
    resource_budget = params["resource_budget"]
    production_limits = params["production_limits"]
    n_items = len(profit_margins)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_items - 1)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)

    def upper_bound_rule(mod, i):
        return mod.x[i] <= production_limits[i]
    model.upper_bounds = pyo.Constraint(model.I, rule=upper_bound_rule)

    def resource_rule(mod):
        return sum(resource_capacities[i] * mod.x[i] for i in mod.I) <= resource_budget
    model.resource_limit = pyo.Constraint(rule=resource_rule)

    def objective_rule(mod):
        return sum(profit_margins[i] * mod.x[i] for i in mod.I)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}