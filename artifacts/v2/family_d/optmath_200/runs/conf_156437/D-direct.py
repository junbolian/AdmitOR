import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand = params["demand"]
    profit_margin = params["profit_margin"]
    markets = range(5)

    model = pyo.ConcreteModel()
    model.supply = pyo.Var(markets, domain=pyo.NonNegativeReals)

    def demand_rule(mod, i):
        return mod.supply[i] == demand[i]
    model.demand_con = pyo.Constraint(markets, rule=demand_rule)

    def obj_rule(mod):
        return sum(profit_margin[i] * mod.supply[i] for i in markets)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}