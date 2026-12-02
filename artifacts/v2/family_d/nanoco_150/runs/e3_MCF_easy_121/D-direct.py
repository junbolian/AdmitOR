import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supplies = params["supplies"]
    coordinates = params["coordinates"]
    arc_costs = params["arc_costs"]
    arc_capacities = params["arc_capacities"]
    arcs = [(0, 2), (0, 3), (1, 2), (1, 3), (2, 4), (2, 5), (3, 4), (3, 5), (0, 4), (0, 5), (1, 4), (1, 5)]
    n_arcs = len(arcs)
    nodes = range(6)
    model = pyo.ConcreteModel()
    model.flow = pyo.Var(range(n_arcs), domain=pyo.NonNegativeReals)
    def objective_rule(mdl):
        return sum(arc_costs[k] * mdl.flow[k] for k in range(n_arcs))
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)
    def capacity_rule(mdl, k):
        return mdl.flow[k] <= arc_capacities[k]
    model.capacity = pyo.Constraint(range(n_arcs), rule=capacity_rule)
    def balance_rule(mdl, i):
        out_flow = sum(mdl.flow[k] for k in range(n_arcs) if arcs[k][0] == i)
        in_flow = sum(mdl.flow[k] for k in range(n_arcs) if arcs[k][1] == i)
        return out_flow - in_flow == supplies[i]
    model.balance = pyo.Constraint(nodes, rule=balance_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}