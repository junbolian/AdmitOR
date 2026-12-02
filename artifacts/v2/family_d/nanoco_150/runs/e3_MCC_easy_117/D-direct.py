import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    coordinates = params["coordinates"]
    arc_min_flow = params["arc_min_flow"]
    arc_max_flow = params["arc_max_flow"]
    arc_unit_cost = params["arc_unit_cost"]
    num_nodes = params["num_nodes"]
    num_arcs = params["num_arcs"]

    arc_list = [
        (0, 1), (0, 2), (0, 3), (0, 5),
        (1, 0), (1, 2),
        (2, 0), (2, 1), (2, 3), (2, 4),
        (3, 2), (3, 4), (3, 5),
        (4, 0), (4, 3), (4, 5),
        (5, 0), (5, 4),
    ]

    model = pyo.ConcreteModel()
    model.arc_idx = pyo.RangeSet(0, num_arcs - 1)
    model.node_idx = pyo.RangeSet(0, num_nodes - 1)

    def flow_bounds(mod, a):
        return (arc_min_flow[a], arc_max_flow[a])

    model.flow = pyo.Var(model.arc_idx, domain=pyo.NonNegativeIntegers, bounds=flow_bounds)

    def total_energy(mod):
        return sum(arc_unit_cost[a] * mod.flow[a] for a in mod.arc_idx)

    model.total_energy = pyo.Objective(rule=total_energy, sense=pyo.minimize)

    def balance(mod, n):
        inflow = sum(mod.flow[a] for a in mod.arc_idx if arc_list[a][1] == n)
        outflow = sum(mod.flow[a] for a in mod.arc_idx if arc_list[a][0] == n)
        return inflow == outflow

    model.balance = pyo.Constraint(model.node_idx, rule=balance)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_energy))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}