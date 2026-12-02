import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    stage_hours = params["stage_hours"]
    time_coeff = params["time_coeff"]
    min_commitment = params["min_commitment"]
    demand_limit = params["demand_limit"]

    model = pyo.ConcreteModel()
    products = range(6)
    stages = range(11)

    def bounds_rule(mdl, p):
        return (min_commitment[p], demand_limit[p])

    model.x = pyo.Var(products, domain=pyo.NonNegativeReals, bounds=bounds_rule)

    def obj_rule(mdl):
        return sum(profit[p] * mdl.x[p] for p in products)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def stage_rule(mdl, s):
        return sum(time_coeff[s * 6 + p] * mdl.x[p] for p in products) <= stage_hours[s]

    model.stage_con = pyo.Constraint(stages, rule=stage_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}