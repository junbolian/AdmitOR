import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    demand = params["demand"]

    companies = range(4)
    products = range(2)
    markets = range(4)

    model = pyo.ConcreteModel()
    model.qty = pyo.Var(companies, products, markets, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(
            profit[c][p][k] * mod.qty[c, p, k]
            for c in companies
            for p in products
            for k in markets
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def meet_demand(mod, p, k):
        return sum(mod.qty[c, p, k] for c in companies) == demand[p][k]

    model.meet_demand = pyo.Constraint(products, markets, rule=meet_demand)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}