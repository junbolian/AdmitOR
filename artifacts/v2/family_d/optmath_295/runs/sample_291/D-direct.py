import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    demand = params["demand"]

    model = pyo.ConcreteModel()

    companies = range(5)
    markets = range(2)

    model.supply = pyo.Var(companies, markets, domain=pyo.NonNegativeReals)

    def demand_rule(mdl, mk):
        return sum(mdl.supply[c, mk] for c in companies) == demand[mk]

    model.demand_con = pyo.Constraint(markets, rule=demand_rule)

    model.obj = pyo.Objective(
        expr=sum(
            profit[c][mk] * model.supply[c, mk]
            for c in companies
            for mk in markets
        ),
        sense=pyo.maximize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}