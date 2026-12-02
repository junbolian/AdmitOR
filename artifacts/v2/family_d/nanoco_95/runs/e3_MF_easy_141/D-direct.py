import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacities = params["capacities"]
    costs = params["costs"]
    arcs = [(0, 1), (1, 2), (1, 7), (2, 3), (2, 6), (3, 4), (3, 8), (3, 9), (4, 5), (4, 8), (5, 6), (6, 7), (7, 8), (7, 9), (8, 9)]
    num_arcs = len(arcs)
    incoming = [[] for _ in range(10)]
    outgoing = [[] for _ in range(10)]
    for idx, (src, dst) in enumerate(arcs):
        outgoing[src].append(idx)
        incoming[dst].append(idx)
    model = pyo.ConcreteModel()
    model.flow = pyo.Var(range(num_arcs), domain=pyo.NonNegativeReals)
    def capacity_rule(mdl, i):
        return mdl.flow[i] <= capacities[i]
    model.capacity_limit = pyo.Constraint(range(num_arcs), rule=capacity_rule)
    def conservation_rule(mdl, node):
        return (sum(mdl.flow[i] for i in incoming[node]) ==
                sum(mdl.flow[i] for i in outgoing[node]))
    model.flow_conservation = pyo.Constraint(range(1, 9), rule=conservation_rule)
    total_delivered = sum(model.flow[i] for i in outgoing[0])
    model.objective = pyo.Objective(expr=total_delivered, sense=pyo.maximize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}