import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_capacities = list(params["arc_capacities"])
    arc_unit_costs = list(params["arc_unit_costs"])
    commodity_supplies = list(params["commodity_supplies"])
    node_coordinates_x = list(params["node_coordinates_x"])
    node_coordinates_y = list(params["node_coordinates_y"])

    arcs = [
        (0, 1), (1, 0), (0, 3), (3, 0), (0, 5), (5, 0),
        (1, 2), (2, 1), (1, 7), (7, 1), (2, 3), (3, 2),
        (2, 6), (6, 2), (2, 7), (7, 2), (3, 4), (4, 3),
        (4, 5), (5, 4), (4, 6), (6, 4), (5, 6), (6, 5),
        (6, 7), (7, 6), (7, 8), (8, 7)
    ]
    num_arcs = 28
    num_nodes = 9
    num_commodities = 2
    sources = [3, 6]
    sinks = [2, 1]

    model = pyo.ConcreteModel()
    model.commodities = pyo.RangeSet(0, num_commodities - 1)
    model.arc_idx = pyo.RangeSet(0, num_arcs - 1)
    model.nodes = pyo.RangeSet(0, num_nodes - 1)

    model.flow = pyo.Var(model.commodities, model.arc_idx, domain=pyo.NonNegativeReals)
    model.max_util = pyo.Var(domain=pyo.NonNegativeReals)
    model.objective = pyo.Objective(expr=model.max_util, sense=pyo.minimize)

    def capacity_rule(m, a):
        return sum(m.flow[k, a] for k in m.commodities) <= arc_capacities[a]
    model.capacity_con = pyo.Constraint(model.arc_idx, rule=capacity_rule)

    def util_rule(m, a):
        return sum(m.flow[k, a] for k in m.commodities) <= model.max_util * arc_capacities[a]
    model.util_con = pyo.Constraint(model.arc_idx, rule=util_rule)

    def balance_rule(m, k, n):
        outflow = sum(m.flow[k, a] for a in m.arc_idx if arcs[a][0] == n)
        inflow = sum(m.flow[k, a] for a in m.arc_idx if arcs[a][1] == n)
        net = outflow - inflow
        if n == sources[k]:
            return net == commodity_supplies[k]
        elif n == sinks[k]:
            return net == -commodity_supplies[k]
        else:
            return net == 0
    model.balance_con = pyo.Constraint(model.commodities, model.nodes, rule=balance_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}