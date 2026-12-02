import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    time_per_unit = params["time_per_unit"]
    time_capacity = params["time_capacity"]
    min_production = params["min_production"]
    max_production = params["max_production"]

    products = range(11)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(products, bounds=lambda m, i: (min_production[i], max_production[i]))

    model.obj = pyo.Objective(
        expr=sum(profit[i] * model.x[i] for i in products),
        sense=pyo.maximize,
    )

    model.time_con = pyo.Constraint(
        expr=sum(time_per_unit[i] * model.x[i] for i in products) <= time_capacity
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}