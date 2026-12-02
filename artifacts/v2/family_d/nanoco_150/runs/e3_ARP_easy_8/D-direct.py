import itertools
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist = params["distance_matrix"]
    mand_segs = params["mandatory_segments"]
    num_nodes = params["num_nodes"]
    num_mandatory_segments = params["num_mandatory_segments"]
    num_vehicles = params["num_vehicles"]
    depot = params["depot"]

    if num_vehicles < 1 or num_mandatory_segments != len(mand_segs) or not (0 <= depot < num_nodes):
        return {"objective": None, "status": "invalid"}

    model = pyo.ConcreteModel()
    nodes = list(range(num_nodes))
    nodes_bal = [i for i in nodes if i != depot]
    edges = [(i, j) for i in nodes for j in nodes if i < j]

    model.x = pyo.Var(edges, domain=pyo.NonNegativeIntegers)
    model.z = pyo.Var(nodes_bal, domain=pyo.NonNegativeIntegers)

    model.obj = pyo.Objective(
        expr=sum(model.x[i, j] * dist[i][j] for (i, j) in edges),
        sense=pyo.minimize,
    )

    model.mandatory_cover = pyo.ConstraintList()
    for seg in mand_segs:
        a = min(int(seg[0]), int(seg[1]))
        b = max(int(seg[0]), int(seg[1]))
        model.mandatory_cover.add(model.x[a, b] >= 1)

    def degree_rule(mdl, i):
        incident = sum(mdl.x[i, j] for j in nodes if j > i) + sum(
            mdl.x[j, i] for j in nodes if j < i
        )
        return incident == 2 * mdl.z[i]

    model.even_degree = pyo.Constraint(nodes_bal, rule=degree_rule)

    model.connectivity = pyo.ConstraintList()
    for r in range(1, num_nodes):
        for subset in itertools.combinations(nodes, r):
            S = set(subset)
            cut_expr = sum(
                model.x[i, j] for (i, j) in edges if (i in S) != (j in S)
            )
            model.connectivity.add(cut_expr >= 1)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}