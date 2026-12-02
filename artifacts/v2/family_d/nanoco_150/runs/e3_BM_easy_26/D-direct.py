import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    edge_list = [
        (0, 3, "revenue_0_3"),
        (0, 4, "revenue_0_4"),
        (1, 8, "revenue_1_8"),
        (2, 3, "revenue_2_3"),
        (2, 6, "revenue_2_6"),
        (2, 7, "revenue_2_7"),
        (3, 6, "revenue_3_6"),
        (3, 7, "revenue_3_7"),
        (3, 8, "revenue_3_8"),
        (3, 9, "revenue_3_9"),
        (4, 5, "revenue_4_5"),
        (4, 6, "revenue_4_6"),
        (4, 7, "revenue_4_7"),
        (4, 8, "revenue_4_8"),
        (4, 9, "revenue_4_9"),
        (5, 7, "revenue_5_7"),
        (6, 7, "revenue_6_7"),
    ]

    revenues = [params[name] for _, _, name in edge_list]
    endpoints = [(u, v) for u, v, _ in edge_list]
    n_edges = len(edge_list)

    model.edges = pyo.RangeSet(0, n_edges - 1)
    model.select = pyo.Var(model.edges, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(revenues[e] * mdl.select[e] for e in mdl.edges)

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    caps = [params["capacity_{}".format(i)] for i in range(10)]

    def capacity_rule(mdl, station):
        return sum(
            mdl.select[e]
            for e in mdl.edges
            if endpoints[e][0] == station or endpoints[e][1] == station
        ) <= caps[station]

    model.capacity_limit = pyo.Constraint(range(10), rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}