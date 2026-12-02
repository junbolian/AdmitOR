import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = [
        params["capacity_DC1"],
        params["capacity_DC2"],
        params["capacity_DC3"],
    ]
    space = [
        params["space_DC1"],
        params["space_DC2"],
        params["space_DC3"],
    ]
    cost = [
        params["cost_DC1"],
        params["cost_DC2"],
        params["cost_DC3"],
    ]
    n_orders = 7
    n_dcs = 3
    model = pyo.ConcreteModel()
    model.orders = pyo.RangeSet(0, n_orders - 1)
    model.dcs = pyo.RangeSet(0, n_dcs - 1)
    model.x = pyo.Var(model.orders, model.dcs, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost[j][i] * mdl.x[i, j] for i in mdl.orders for j in mdl.dcs)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.dcs) == 1

    model.assign = pyo.Constraint(model.orders, rule=assign_rule)

    def cap_rule(mdl, j):
        return sum(space[j][i] * mdl.x[i, j] for i in mdl.orders) <= capacity[j]

    model.cap = pyo.Constraint(model.dcs, rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}