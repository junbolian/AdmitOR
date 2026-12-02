import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["assignment_cost"]
    n = len(cost)
    model = pyo.ConcreteModel()
    model.devs = pyo.RangeSet(0, n - 1)
    model.bugs = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.devs, model.bugs, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in mdl.devs for j in mdl.bugs)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def dev_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.bugs) == 1

    model.dev_con = pyo.Constraint(model.devs, rule=dev_rule)

    def bug_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.devs) == 1

    model.bug_con = pyo.Constraint(model.bugs, rule=bug_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}