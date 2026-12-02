import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = list(range(10))
    arcs = [
        (0, 1), (1, 2), (1, 4), (1, 5), (1, 6), (1, 7),
        (2, 3), (3, 4), (4, 5), (4, 8), (4, 9),
        (5, 6), (5, 7), (6, 7), (7, 8), (7, 9), (8, 9),
    ]
    cost = {
        (0, 1): params["arc_cost_0_1"],
        (1, 2): params["arc_cost_1_2"],
        (1, 4): params["arc_cost_1_4"],
        (1, 5): params["arc_cost_1_5"],
        (1, 6): params["arc_cost_1_6"],
        (1, 7): params["arc_cost_1_7"],
        (2, 3): params["arc_cost_2_3"],
        (3, 4): params["arc_cost_3_4"],
        (4, 5): params["arc_cost_4_5"],
        (4, 8): params["arc_cost_4_8"],
        (4, 9): params["arc_cost_4_9"],
        (5, 6): params["arc_cost_5_6"],
        (5, 7): params["arc_cost_5_7"],
        (6, 7): params["arc_cost_6_7"],
        (7, 8): params["arc_cost_7_8"],
        (7, 9): params["arc_cost_7_9"],
        (8, 9): params["arc_cost_8_9"],
    }
    cap = params["arc_capacity"]
    supply = {n: 0 for n in nodes}
    supply[0] = params["source_supply"]
    supply[9] = params["sink_supply"]

    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals, bounds=(0, cap))

    def obj_rule(m):
        return sum(cost[a] * m.flow[a] for a in arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(m, n):
        inflow = sum(m.flow[i, j] for (i, j) in arcs if j == n)
        outflow = sum(m.flow[i, j] for (i, j) in arcs if i == n)
        return outflow - inflow == supply[n]
    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}