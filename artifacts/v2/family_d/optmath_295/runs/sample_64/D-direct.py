import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    resource_consumption = params["resource_consumption"]
    resource_capacity = params["resource_capacity"]
    production_limits = params["production_limits"]
    n = len(profit)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals, bounds=lambda m, i: (0, production_limits[i]))
    model.obj = pyo.Objective(expr=sum(profit[i] * model.x[i] for i in model.I), sense=pyo.maximize)
    model.resource_con = pyo.Constraint(expr=sum(resource_consumption[i] * model.x[i] for i in model.I) <= resource_capacity)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}