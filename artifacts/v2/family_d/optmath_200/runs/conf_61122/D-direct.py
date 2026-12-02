import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand = params["demand"]
    profit = params["profit"]

    model = pyo.ConcreteModel()

    companies = range(4)
    markets = range(5)
    products = range(2)

    model.supply = pyo.Var(companies, markets, products, domain=pyo.NonNegativeReals)

    def demand_rule(mdl, mk, pr):
        return sum(mdl.supply[co, mk, pr] for co in companies) == demand[mk][pr]

    model.demand_con = pyo.Constraint(markets, products, rule=demand_rule)

    def obj_rule(mdl):
        return sum(
            profit[co][mk][pr] * mdl.supply[co, mk, pr]
            for co in companies
            for mk in markets
            for pr in products
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or solver failed"}
    return {"objective": obj_val, "status": "optimal"}