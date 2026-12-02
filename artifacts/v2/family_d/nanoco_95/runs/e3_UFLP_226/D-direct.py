import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    costs = params["location_investment_cost"]
    dist = params["distance_matrix"]
    n_sites = len(costs)
    n_demand = len(dist)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_demand - 1)
    model.J = pyo.RangeSet(0, n_sites - 1)

    model.y = pyo.Var(model.J, domain=pyo.Binary)
    model.x = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def obj_rule(mdl):
        invest = sum(costs[j] * mdl.y[j] for j in mdl.J)
        travel = sum(dist[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
        return invest + travel

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) == 1

    model.assign_con = pyo.Constraint(model.I, rule=assign_rule)

    def link_rule(mdl, i, j):
        return mdl.x[i, j] <= mdl.y[j]

    model.link_con = pyo.Constraint(model.I, model.J, rule=link_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}