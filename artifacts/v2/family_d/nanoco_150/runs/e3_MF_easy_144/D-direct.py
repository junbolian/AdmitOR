import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacities = params["capacities"]
    unit_costs = params["unit_costs"]
    node_coordinates = params["node_coordinates"]
    edges = [(0, 1), (1, 2), (1, 4), (1, 5), (1, 7), (2, 3), (3, 4), (4, 5), (4, 8), (4, 9), (5, 6), (5, 7), (6, 7), (7, 8), (8, 9)]
    model = pyo.ConcreteModel()
    n_edges = len(edges)

    def flow_bounds(mdl, i):
        return (0, capacities[i])

    model.flow = pyo.Var(range(n_edges), domain=pyo.NonNegativeReals, bounds=flow_bounds)
    intermediate = [1, 2, 3, 4, 5, 6, 7, 8]

    def conservation_rule(mdl, node):
        inflow = sum(mdl.flow[i] for i in range(n_edges) if edges[i][1] == node)
        outflow = sum(mdl.flow[i] for i in range(n_edges) if edges[i][0] == node)
        return inflow == outflow

    model.conservation = pyo.Constraint(intermediate, rule=conservation_rule)

    def total_delivered_rule(mdl):
        return sum(mdl.flow[i] for i in range(n_edges) if edges[i][0] == 0)

    model.total_delivered = pyo.Objective(rule=total_delivered_rule, sense=pyo.maximize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_delivered))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}