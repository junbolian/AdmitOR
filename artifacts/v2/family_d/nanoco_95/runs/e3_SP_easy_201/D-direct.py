import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = list(range(10))
    arcs = [
        (0, 1), (0, 7), (1, 2), (1, 7), (2, 3), (2, 6),
        (3, 4), (3, 5), (3, 8), (3, 9), (4, 5), (4, 8),
        (5, 6), (6, 7), (7, 8), (7, 9), (8, 9)
    ]
    cost_names = [
        "arc_cost_0_1", "arc_cost_0_7", "arc_cost_1_2", "arc_cost_1_7",
        "arc_cost_2_3", "arc_cost_2_6", "arc_cost_3_4", "arc_cost_3_5",
        "arc_cost_3_8", "arc_cost_3_9", "arc_cost_4_5", "arc_cost_4_8",
        "arc_cost_5_6", "arc_cost_6_7", "arc_cost_7_8", "arc_cost_7_9",
        "arc_cost_8_9"
    ]
    costs = {arcs[k]: params[cost_names[k]] for k in range(len(arcs))}
    supply = {0: params["supply_source"]}
    for n in range(1, 9):
        supply[n] = params["intermediate_supply"]
    supply[9] = -params["demand_sink"]
    model.flow = pyo.Var(arcs, bounds=(0, 1))

    def balance_rule(mdl, n):
        outflow = sum(mdl.flow[i, j] for (i, j) in arcs if i == n)
        inflow = sum(mdl.flow[i, j] for (i, j) in arcs if j == n)
        return outflow - inflow == supply[n]

    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    def objective_rule(mdl):
        return sum(costs[a] * mdl.flow[a] for a in arcs)

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}