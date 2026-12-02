import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    demand = params["demand"]
    companies = range(3)
    markets = range(4)
    products = range(2)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(companies, markets, products, domain=pyo.NonNegativeReals)
    def objective_rule(mdl):
        return sum(profit[c][mk][p] * mdl.x[c, mk, p]
                   for c in companies for mk in markets for p in products)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)
    def demand_rule(mdl, mk, p):
        return sum(mdl.x[c, mk, p] for c in companies) == demand[mk][p]
    model.demand_con = pyo.Constraint(markets, products, rule=demand_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}