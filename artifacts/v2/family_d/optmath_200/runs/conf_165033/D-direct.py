import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    values = params["values"]
    weights = params["weights"]
    n_items = len(values)
    model = pyo.ConcreteModel()
    model.ITEMS = pyo.RangeSet(0, n_items - 1)
    model.select = pyo.Var(model.ITEMS, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(values[i] * mdl.select[i] for i in mdl.ITEMS)

    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def capacity_rule(mdl):
        return sum(weights[i] * mdl.select[i] for i in mdl.ITEMS) <= capacity

    model.capacity_limit = pyo.Constraint(rule=capacity_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}