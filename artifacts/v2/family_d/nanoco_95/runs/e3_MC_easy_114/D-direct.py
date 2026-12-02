import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_nodes = params["num_nodes"]
    source = params["source"]
    sink = params["sink"]
    coords_x = params["coords_x"]
    coords_y = params["coords_y"]
    arc_capacities = params["arc_capacities"]
    arc_unit_costs = params["arc_unit_costs"]
    arcs = [(0, 1), (1, 2), (1, 4), (1, 5), (1, 7), (2, 3), (3, 4), (4, 5), (4, 8), (4, 9), (5, 6), (5, 7), (6, 7), (7, 8), (8, 9)]
    model = pyo.ConcreteModel()
    model.node_set = pyo.RangeSet(0, num_nodes - 1)
    model.arc_idx = pyo.RangeSet(0, len(arcs) - 1)
    model.in_S = pyo.Var(model.node_set, domain=pyo.Binary)
    model.in_S[source].fix(1)
    model.in_S[sink].fix(0)
    model.cut_indicator = pyo.Var(model.arc_idx, domain=pyo.NonNegativeReals)
    def cut_indicator_rule(mdl, a):
        i, j = arcs[a]
        return mdl.cut_indicator[a] >= mdl.in_S[i] - mdl.in_S[j]
    model.cut_con = pyo.Constraint(model.arc_idx, rule=cut_indicator_rule)
    def objective_rule(mdl):
        return sum(arc_unit_costs[a] * mdl.cut_indicator[a] for a in mdl.arc_idx)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}