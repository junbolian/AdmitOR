import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    p = params["p"]
    n_nodes = params["n_nodes"]
    big_M = params["big_M"]
    dist = {
        (0, 1): params["dist_0_1"],
        (0, 2): params["dist_0_2"],
        (0, 3): params["dist_0_3"],
        (0, 4): params["dist_0_4"],
        (1, 2): params["dist_1_2"],
        (1, 3): params["dist_1_3"],
        (1, 4): params["dist_1_4"],
        (2, 3): params["dist_2_3"],
        (2, 4): params["dist_2_4"],
        (3, 4): params["dist_3_4"],
    }
    nodes = list(range(n_nodes))
    pairs = list(dist.keys())

    model = pyo.ConcreteModel()
    model.x = pyo.Var(nodes, domain=pyo.Binary)
    model.y = pyo.Var(pairs, domain=pyo.Binary)
    model.z = pyo.Var(domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(expr=model.z, sense=pyo.maximize)
    model.cardinality = pyo.Constraint(expr=sum(model.x[i] for i in nodes) == p)

    model.link_upper_i = pyo.ConstraintList()
    model.link_upper_j = pyo.ConstraintList()
    model.link_lower = pyo.ConstraintList()
    model.min_dist_constr = pyo.ConstraintList()
    for i, j in pairs:
        model.link_upper_i.add(model.y[i, j] <= model.x[i])
        model.link_upper_j.add(model.y[i, j] <= model.x[j])
        model.link_lower.add(model.y[i, j] >= model.x[i] + model.x[j] - 1)
        model.min_dist_constr.add(model.z + big_M * model.y[i, j] <= big_M + dist[i, j])

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}