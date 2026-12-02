import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    companies = range(3)
    products = range(2)
    markets = range(4)
    demand = [
        params["demand_p0"],
        params["demand_p1"]
    ]
    profit = [
        [
            params["profit_company0_product0"],
            params["profit_company0_product1"]
        ],
        [
            params["profit_company1_product0"],
            params["profit_company1_product1"]
        ],
        [
            params["profit_company2_product0"],
            params["profit_company2_product1"]
        ]
    ]
    model.supply = pyo.Var(companies, products, markets, domain=pyo.NonNegativeReals)

    def total_profit_rule(mdl):
        return sum(
            profit[c][p][k] * mdl.supply[c, p, k]
            for c in companies
            for p in products
            for k in markets
        )

    model.total_profit = pyo.Objective(rule=total_profit_rule, sense=pyo.maximize)

    def meet_demand_rule(mdl, p, k):
        return sum(mdl.supply[c, p, k] for c in companies) == demand[p][k]

    model.meet_demand = pyo.Constraint(products, markets, rule=meet_demand_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_profit))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "failed"}