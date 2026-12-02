import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacities = params["capacities"]
    costs = params["costs"]
    supplies = params["supplies"]
    coordinates = params["coordinates"]
    arc_list = [
        (0, 1), (0, 2), (0, 6), (0, 8),
        (1, 2),
        (2, 3), (2, 7),
        (3, 4),
        (4, 5), (4, 7), (4, 8),
        (5, 6), (5, 9),
        (6, 7), (6, 8),
        (7, 8),
        (8, 9)
    ]
    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=arc_list, dimen=2)
    cap = {arc_list[k]: capacities[k] for k in range(len(arc_list))}
    cost = {arc_list[k]: costs[k] for k in range(len(arc_list))}
    def flow_bounds(m, i, j):
        return (0, cap[(i, j)])
    model.flow = pyo.Var(model.arcs, bounds=flow_bounds)
    def total_cost_rule(m):
        return sum(cost[(i, j)] * m.flow[i, j] for (i, j) in m.arcs)
    model.total_cost = pyo.Objective(rule=total_cost_rule, sense=pyo.minimize)
    def balance_rule(m, n):
        outflow = sum(m.flow[i, j] for (i, j) in m.arcs if i == n)
        inflow = sum(m.flow[i, j] for (i, j) in m.arcs if j == n)
        return outflow - inflow == supplies[n]
    model.balance = pyo.Constraint(range(10), rule=balance_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}