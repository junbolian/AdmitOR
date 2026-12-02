import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    num_nodes = params["num_nodes"]
    nodes = list(range(num_nodes))
    pairs = [(i, j) for i in nodes for j in nodes if i < j]
    big_M = params["big_M"]
    exact_count = params["exact_selection_count"]
    lb = params["min_distance_lower_bound"]
    ub = params["min_distance_upper_bound"]

    model.x = pyo.Var(nodes, domain=pyo.Binary)
    model.y = pyo.Var(pairs, domain=pyo.Binary)
    model.MinDistance = pyo.Var(bounds=(lb, ub))
    model.obj = pyo.Objective(expr=model.MinDistance, sense=pyo.maximize)

    model.selection_count = pyo.Constraint(expr=sum(model.x[i] for i in nodes) == exact_count)

    def link_upper_i(mdl, i, j):
        return mdl.y[i, j] <= mdl.x[i]
    model.link_upper_i = pyo.Constraint(pairs, rule=link_upper_i)

    def link_upper_j(mdl, i, j):
        return mdl.y[i, j] <= mdl.x[j]
    model.link_upper_j = pyo.Constraint(pairs, rule=link_upper_j)

    def link_lower(mdl, i, j):
        return mdl.y[i, j] >= mdl.x[i] + mdl.x[j] - 1
    model.link_lower = pyo.Constraint(pairs, rule=link_lower)

    def min_dist_rule(mdl, i, j):
        dist = abs(i - j)
        return mdl.MinDistance <= dist + big_M * (1 - mdl.y[i, j])
    model.min_dist_con = pyo.Constraint(pairs, rule=min_dist_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}