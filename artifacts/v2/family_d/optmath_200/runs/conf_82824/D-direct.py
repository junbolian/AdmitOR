import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    suppliers = [0, 1, 2]
    products = [0, 1, 2]
    markets = [0, 1]
    demand = {
        0: params["demand_market0"],
        1: params["demand_market1"],
    }
    profit = {
        (0, 0): params["profit_supplier0_market0"],
        (0, 1): params["profit_supplier0_market1"],
        (1, 0): params["profit_supplier1_market0"],
        (1, 1): params["profit_supplier1_market1"],
        (2, 0): params["profit_supplier2_market0"],
        (2, 1): params["profit_supplier2_market1"],
    }
    model.qty = pyo.Var(suppliers, products, markets, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            profit[(s, mkt)][p] * mdl.qty[s, p, mkt]
            for s in suppliers
            for p in products
            for mkt in markets
        )

    model.total_profit = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def demand_rule(mdl, mkt, p):
        return sum(mdl.qty[s, p, mkt] for s in suppliers) == demand[mkt][p]

    model.meet_demand = pyo.Constraint(markets, products, rule=demand_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_profit))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}