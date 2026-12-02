import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    companies = [0, 1, 2, 3]
    products = [0, 1]
    markets = [0, 1, 2]

    demand = {
        (0, 0): params["demand_p0_m0"],
        (1, 0): params["demand_p1_m0"],
        (0, 1): params["demand_p0_m1"],
        (1, 1): params["demand_p1_m1"],
        (0, 2): params["demand_p0_m2"],
        (1, 2): params["demand_p1_m2"],
    }

    profit = {}
    for c in companies:
        for p in products:
            for m in markets:
                profit[c, p, m] = params[f"profit_c{c}_p{p}_m{m}"]

    model.supply = pyo.Var(companies, products, markets, domain=pyo.NonNegativeReals)

    def meet_demand(model, p, m):
        return sum(model.supply[c, p, m] for c in companies) == demand[p, m]

    model.demand_con = pyo.Constraint(products, markets, rule=meet_demand)

    def total_profit(model):
        return sum(
            profit[c, p, m] * model.supply[c, p, m]
            for c in companies
            for p in products
            for m in markets
        )

    model.total_profit = pyo.Objective(rule=total_profit, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_profit))
    except Exception:
        return {"objective": None, "status": "solve failed"}
    return {"objective": obj_val, "status": "optimal"}