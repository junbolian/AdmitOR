import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    stage_capacity = params["stage_capacity"]
    min_production = params["min_production"]
    max_demand = params["max_demand"]
    raw_time = params["stage_time"]
    n_prod = 6
    n_stage = 11
    if isinstance(raw_time[0], (list, tuple)):
        time_matrix = raw_time
    else:
        time_matrix = [raw_time[s * n_prod:(s + 1) * n_prod] for s in range(n_stage)]

    model = pyo.ConcreteModel()
    model.products = pyo.RangeSet(0, n_prod - 1)
    model.stages = pyo.RangeSet(0, n_stage - 1)
    model.x = pyo.Var(
        model.products,
        bounds=lambda m, p: (min_production[p], max_demand[p]),
        domain=pyo.NonNegativeReals,
    )

    def obj_rule(m):
        return sum(profit[p] * m.x[p] for p in m.products)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def cap_rule(m, s):
        return sum(time_matrix[s][p] * m.x[p] for p in m.products) <= stage_capacity[s]

    model.capacity = pyo.Constraint(model.stages, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "solve failed"}