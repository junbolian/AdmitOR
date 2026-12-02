import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    edge_weights = params["edge_weights"]
    station_capacities = params["station_capacities"]
    edges = [
        (0, 6), (0, 8), (1, 3), (1, 6), (1, 7), (1, 9),
        (2, 6), (2, 8), (2, 9), (3, 7), (4, 5), (4, 7),
        (4, 8), (4, 9), (5, 6), (5, 9), (6, 8)
    ]
    n_edges = len(edges)
    n_stations = 10
    incidents = [[] for _ in range(n_stations)]
    for e_idx, (u, v) in enumerate(edges):
        incidents[u].append(e_idx)
        incidents[v].append(e_idx)
    model = pyo.ConcreteModel()
    model.edges = pyo.RangeSet(0, n_edges - 1)
    model.stations = pyo.RangeSet(0, n_stations - 1)
    model.x = pyo.Var(model.edges, domain=pyo.Binary)
    def objective_rule(mdl):
        return sum(edge_weights[e] * mdl.x[e] for e in mdl.edges)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)
    def capacity_rule(mdl, s):
        return sum(mdl.x[e] for e in incidents[s]) <= station_capacities[s]
    model.capacity = pyo.Constraint(model.stations, rule=capacity_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}