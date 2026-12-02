import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_per_unit = params["profit_per_unit"]
    time_per_unit = params["time_per_unit"]
    time_capacity = params["time_capacity"]
    min_production = params["min_production"]
    max_production = params["max_production"]

    model = pyo.ConcreteModel()
    products = range(11)

    model.x = pyo.Var(products, domain=pyo.NonNegativeReals)
    for i in products:
        model.x[i].setlb(min_production[i])
        model.x[i].setub(max_production[i])

    model.obj = pyo.Objective(
        expr=sum(profit_per_unit[i] * model.x[i] for i in products),
        sense=pyo.maximize,
    )

    model.time_capacity_con = pyo.Constraint(
        expr=sum(time_per_unit[i] * model.x[i] for i in products) <= time_capacity
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}