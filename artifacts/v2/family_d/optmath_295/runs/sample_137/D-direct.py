import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    stage_time_available = params["stage_time_available"]
    time_per_unit = params["time_per_unit"]
    lower_bound = params["lower_bound"]
    upper_bound = params["upper_bound"]

    n_products = len(profit)
    n_stages = len(stage_time_available)

    model = pyo.ConcreteModel()
    model.products = pyo.RangeSet(0, n_products - 1)
    model.stages = pyo.RangeSet(0, n_stages - 1)

    model.x = pyo.Var(
        model.products,
        bounds=lambda mod, i: (lower_bound[i], upper_bound[i]),
    )

    model.obj = pyo.Objective(
        expr=sum(profit[i] * model.x[i] for i in model.products),
        sense=pyo.maximize,
    )

    def stage_rule(mod, s):
        return (
            sum(time_per_unit[s][i] * mod.x[i] for i in mod.products)
            <= stage_time_available[s]
        )

    model.stage_con = pyo.Constraint(model.stages, rule=stage_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}