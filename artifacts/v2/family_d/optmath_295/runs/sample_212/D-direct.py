import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit = params["profit"]
    resource_coeff = params["resource_coeff"]
    resource_limit = params["resource_limit"]
    capacity = params["capacity"]
    n = 43

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)

    def cap_rule(m, i):
        return m.x[i] <= capacity[i]
    model.cap_con = pyo.Constraint(model.I, rule=cap_rule)

    def res_rule(m):
        return sum(resource_coeff[i] * m.x[i] for i in m.I) <= resource_limit
    model.res_con = pyo.Constraint(rule=res_rule)

    def obj_rule(m):
        return sum(profit[i] * m.x[i] for i in m.I)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}