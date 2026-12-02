import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    supply0 = params["supply_node0"]
    supply1 = params["supply_node1"]
    demand5 = params["demand_node5"]
    demand6 = params["demand_node6"]
    fixed_costs = params["fixed_cost_matrix"]
    variable_costs = params["variable_cost_matrix"]
    capacities = params["capacity_matrix"]
    arcs = [
        (0, 1), (1, 0), (0, 2), (2, 0), (0, 3), (3, 0), (0, 4), (4, 0),
        (0, 5), (5, 0), (0, 6), (6, 0), (1, 2), (2, 1), (1, 3), (3, 1),
        (1, 4), (4, 1), (1, 5), (5, 1), (1, 6), (6, 1), (2, 3), (3, 2),
        (2, 4), (4, 2), (2, 5), (5, 2), (2, 6), (6, 2), (3, 4), (4, 3),
        (3, 5), (5, 3), (3, 6), (6, 3), (4, 5), (5, 4), (4, 6), (6, 4),
        (5, 6), (6, 5)
    ]
    arc_params = {}
    for k, arc in enumerate(arcs):
        arc_params[arc] = {
            "fixed": fixed_costs[k],
            "variable": variable_costs[k],
            "capacity": capacities[k]
        }
    nodes = [0, 1, 2, 3, 4, 5, 6]
    net_outflow = {
        0: supply0,
        1: supply1,
        2: 0,
        3: 0,
        4: 0,
        5: -demand5,
        6: -demand6
    }
    model.ARCS = pyo.Set(initialize=arcs, dimen=2)
    model.x = pyo.Var(model.ARCS, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.ARCS, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(
            arc_params[(i, j)]["fixed"] * mdl.y[i, j]
            + arc_params[(i, j)]["variable"] * mdl.x[i, j]
            for (i, j) in arcs
        )
    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def capacity_rule(mdl, i, j):
        return mdl.x[i, j] <= arc_params[(i, j)]["capacity"] * mdl.y[i, j]
    model.capacity_limit = pyo.Constraint(model.ARCS, rule=capacity_rule)

    def balance_rule(mdl, n):
        out_flow = sum(mdl.x[i, j] for (i, j) in arcs if i == n)
        in_flow = sum(mdl.x[i, j] for (i, j) in arcs if j == n)
        return out_flow - in_flow == net_outflow[n]
    model.flow_balance = pyo.Constraint(nodes, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}