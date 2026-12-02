import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    stage_capacity = params["stage_capacity"]
    time_coeff = params["time_coeff"]
    min_production = params["min_production"]
    market_demand = params["market_demand"]

    model = pyo.ConcreteModel()
    products = range(6)
    stages = range(11)

    model.qty = pyo.Var(products, domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=sum(profit[p] * model.qty[p] for p in products),
        sense=pyo.maximize,
    )

    def stage_limit(m, s):
        return sum(time_coeff[s][p] * m.qty[p] for p in products) <= stage_capacity[s]

    model.stage_limit = pyo.Constraint(stages, rule=stage_limit)

    def lower_bound(m, p):
        return m.qty[p] >= min_production[p]

    model.lower_bound = pyo.Constraint(products, rule=lower_bound)

    def upper_bound(m, p):
        return m.qty[p] <= market_demand[p]

    model.upper_bound = pyo.Constraint(products, rule=upper_bound)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}