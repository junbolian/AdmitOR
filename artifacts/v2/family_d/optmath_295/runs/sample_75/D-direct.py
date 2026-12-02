import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    resource_use = params["resource_use"]
    resource_budget = params["resource_budget"]
    capacity = params["capacity"]
    items = range(13)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(items, domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i):
        return mdl.x[i] <= capacity[i]
    model.cap_con = pyo.Constraint(items, rule=cap_rule)

    def res_rule(mdl):
        return sum(resource_use[i] * mdl.x[i] for i in items) <= resource_budget
    model.res_con = pyo.Constraint(rule=res_rule)

    def obj_rule(mdl):
        return sum(profit[i] * mdl.x[i] for i in items)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible or failed'}