import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand = params["demand"]
    profit = params["profit"]

    model = pyo.ConcreteModel()

    companies = range(5)
    products = range(3)
    markets = range(3)

    model.supply = pyo.Var(companies, products, markets, domain=pyo.NonNegativeReals)

    def demand_rule(mdl, p, k):
        return sum(mdl.supply[c, p, k] for c in companies) == demand[p][k]

    model.demand_con = pyo.Constraint(products, markets, rule=demand_rule)

    def obj_rule(mdl):
        return sum(
            profit[c][p][k] * mdl.supply[c, p, k]
            for c in companies
            for p in products
            for k in markets
        )

    model.total_profit = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_profit))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}