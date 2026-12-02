import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    values = params["values"]
    weights = params["weights"]
    budget = params["budget"]
    n = len(values)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(values[i] * mod.x[i] for i in mod.I)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def budget_rule(mod):
        return sum(weights[i] * mod.x[i] for i in mod.I) <= budget

    model.budget_con = pyo.Constraint(rule=budget_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}