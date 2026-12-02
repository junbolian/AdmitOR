import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = list(range(6))
    stages = list(range(11))
    profit = params["profit_per_unit"]
    hours = params["stage_hours"]
    coeffs = params["time_coeffs"]
    min_p = params["min_production"]
    max_d = params["max_demand"]

    model.prod_qty = pyo.Var(products, domain=pyo.NonNegativeReals)

    model.total_profit = pyo.Objective(
        expr=sum(profit[p] * model.prod_qty[p] for p in products),
        sense=pyo.maximize,
    )

    model.stage_limits = pyo.ConstraintList()
    for s in stages:
        model.stage_limits.add(
            sum(coeffs[s][p] * model.prod_qty[p] for p in products) <= hours[s]
        )

    model.bound_limits = pyo.ConstraintList()
    for p in products:
        model.bound_limits.add(model.prod_qty[p] >= min_p[p])
        model.bound_limits.add(model.prod_qty[p] <= max_d[p])

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_profit))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}