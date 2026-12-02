import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand = params["demand"]
    profit0 = params["profit_company0"]
    profit1 = params["profit_company1"]

    def cell(data, i, j):
        # Nested market-major lists, or a flat market-major sequence of length 12.
        try:
            return data[i][j]
        except TypeError:
            return data[i * 3 + j]

    model = pyo.ConcreteModel()
    markets = range(4)
    products = range(3)
    companies = (0, 1)

    model.supply = pyo.Var(companies, markets, products, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(
            cell(profit0, mkt, prd) * mod.supply[0, mkt, prd]
            + cell(profit1, mkt, prd) * mod.supply[1, mkt, prd]
            for mkt in markets
            for prd in products
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def demand_rule(mod, mkt, prd):
        return (
            mod.supply[0, mkt, prd] + mod.supply[1, mkt, prd]
            == cell(demand, mkt, prd)
        )

    model.demand_con = pyo.Constraint(markets, products, rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except (ValueError, TypeError):
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}