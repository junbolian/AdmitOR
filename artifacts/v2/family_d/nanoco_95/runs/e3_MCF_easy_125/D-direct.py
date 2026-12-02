import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = [
        params["supply_0"],
        params["supply_1"],
        params["supply_2"],
        params["supply_3"],
        -params["demand_4"],
        -params["demand_5"],
    ]
    coord_x = params["coord_x"]
    coord_y = params["coord_y"]
    capacity = params["capacity"]
    unit_cost = params["unit_cost"]
    arcs = [
        (0, 2), (0, 3), (1, 2), (1, 3),
        (2, 4), (2, 5), (3, 4), (3, 5),
        (0, 4), (0, 5), (1, 4), (1, 5),
    ]
    model = pyo.ConcreteModel()
    model.flow = pyo.Var(range(12), domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i):
        return mdl.flow[i] <= capacity[i]

    model.cap_con = pyo.Constraint(range(12), rule=cap_rule)

    def balance_rule(mdl, n):
        outflow = sum(mdl.flow[i] for i, (u, v) in enumerate(arcs) if u == n)
        inflow = sum(mdl.flow[i] for i, (u, v) in enumerate(arcs) if v == n)
        return outflow - inflow == supply[n]

    model.balance = pyo.Constraint(range(6), rule=balance_rule)

    def obj_rule(mdl):
        return sum(unit_cost[i] * mdl.flow[i] for i in range(12))

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}