import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    n = len(cost)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.J = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def agent_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) == 1
    model.agent_con = pyo.Constraint(model.I, rule=agent_rule)

    def ticket_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) == 1
    model.ticket_con = pyo.Constraint(model.J, rule=ticket_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}