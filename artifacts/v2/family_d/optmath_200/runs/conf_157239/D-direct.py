import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    values = params["values"]
    weights = params["weights"]
    capacity = params["capacity"]
    n = len(values)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(values[i] * mdl.x[i] for i in mdl.I)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def cap_rule(mdl):
        return sum(weights[i] * mdl.x[i] for i in mdl.I) <= capacity
    model.cap = pyo.Constraint(rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}