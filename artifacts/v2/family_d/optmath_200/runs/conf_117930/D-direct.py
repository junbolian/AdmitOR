import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4, 5, 6]
    arcs = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (1, 2), (1, 3)]
    cost = {
        (0, 1): params["cost_0_1"],
        (0, 2): params["cost_0_2"],
        (0, 3): params["cost_0_3"],
        (0, 4): params["cost_0_4"],
        (0, 5): params["cost_0_5"],
        (0, 6): params["cost_0_6"],
        (1, 2): params["cost_1_2"],
        (1, 3): params["cost_1_3"],
    }
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(cost[a] * model.x[a] for a in arcs),
        sense=pyo.minimize,
    )
    supply = {n: 0.0 for n in nodes}
    supply[0] = params["node_0_supply"]
    supply[6] = -params["node_6_demand"]

    def balance_rule(m, n):
        outflow = sum(m.x[i, j] for (i, j) in arcs if i == n)
        inflow = sum(m.x[i, j] for (i, j) in arcs if j == n)
        return outflow - inflow == supply[n]

    model.balance = pyo.Constraint(nodes, rule=balance_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}