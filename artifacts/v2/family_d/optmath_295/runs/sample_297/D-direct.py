import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def solve(params):
    model = pyo.ConcreteModel()

    n = int(params["num_nodes"])
    node_ids = list(range(n))
    big_m = params["bigM"]
    k = params["num_selected"]

    dist = {
        (i, j): params[f"dist_{i}_{j}"]
        for i in node_ids
        for j in node_ids
        if i != j
    }
    pair_ids = list(dist.keys())

    model.selected = pyo.Var(node_ids, domain=pyo.Binary)
    model.pair = pyo.Var(pair_ids, domain=pyo.Binary)
    model.min_dist = pyo.Var(domain=pyo.Reals)

    model.obj = pyo.Objective(expr=model.min_dist, sense=pyo.maximize)

    def select_exact(mdl):
        return sum(mdl.selected[i] for i in node_ids) == k

    model.select_exact = pyo.Constraint(rule=select_exact)

    def pair_upper_i(mdl, i, j):
        return mdl.pair[i, j] <= mdl.selected[i]

    def pair_upper_j(mdl, i, j):
        return mdl.pair[i, j] <= mdl.selected[j]

    def pair_lower(mdl, i, j):
        return mdl.pair[i, j] >= mdl.selected[i] + mdl.selected[j] - 1

    model.pair_upper_i = pyo.Constraint(pair_ids, rule=pair_upper_i)
    model.pair_upper_j = pyo.Constraint(pair_ids, rule=pair_upper_j)
    model.pair_lower = pyo.Constraint(pair_ids, rule=pair_lower)

    def dispersion(mdl, i, j):
        return mdl.min_dist <= dist[i, j] + big_m * (1 - mdl.pair[i, j])

    model.dispersion = pyo.Constraint(pair_ids, rule=dispersion)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}