import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    n = 5
    model = pyo.ConcreteModel()
    model.advertisers = pyo.RangeSet(0, n - 1)
    model.slots = pyo.RangeSet(0, n - 1)
    model.assign = pyo.Var(model.advertisers, model.slots, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(cost_matrix[i][j] * mdl.assign[i, j]
                   for i in mdl.advertisers for j in mdl.slots)

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def one_slot_per_advertiser(mdl, i):
        return sum(mdl.assign[i, j] for j in mdl.slots) == 1

    model.advertiser_assign = pyo.Constraint(model.advertisers, rule=one_slot_per_advertiser)

    def one_advertiser_per_slot(mdl, j):
        return sum(mdl.assign[i, j] for i in mdl.advertisers) == 1

    model.slot_fill = pyo.Constraint(model.slots, rule=one_advertiser_per_slot)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}