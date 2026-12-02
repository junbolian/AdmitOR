import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    node_coords = params["node_coords"]
    capacities = params["capacities"]
    unit_costs = params["unit_costs"]
    arcs = [
        (0, 1), (0, 2), (0, 6), (0, 8),
        (1, 2), (1, 5),
        (2, 3), (2, 6),
        (3, 4),
        (4, 5),
        (5, 6),
        (6, 7), (6, 8),
        (7, 8)
    ]
    model = pyo.ConcreteModel()
    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)
    model.cap_limits = pyo.ConstraintList()
    for k, (i, j) in enumerate(arcs):
        model.cap_limits.add(model.flow[i, j] <= capacities[k])
    model.flow_balance = pyo.ConstraintList()
    for n in range(1, 8):
        inflow = sum(model.flow[i, j] for (i, j) in arcs if j == n)
        outflow = sum(model.flow[i, j] for (i, j) in arcs if i == n)
        model.flow_balance.add(inflow == outflow)
    model.max_volume = pyo.Objective(
        expr=sum(model.flow[i, j] for (i, j) in arcs if i == 0),
        sense=pyo.maximize
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.max_volume))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}