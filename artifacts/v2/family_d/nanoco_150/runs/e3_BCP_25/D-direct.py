import math
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    zones = range(7)
    weights = [
        params["edge_0_1_weight"],
        params["edge_0_2_weight"],
        params["edge_0_4_weight"],
        params["edge_1_2_weight"],
        params["edge_1_6_weight"],
        params["edge_2_3_weight"],
        params["edge_2_6_weight"],
        params["edge_3_5_weight"],
    ]
    edges = [
        (0, 1, weights[0]),
        (0, 2, weights[1]),
        (0, 4, weights[2]),
        (1, 2, weights[3]),
        (1, 6, weights[4]),
        (2, 3, weights[5]),
        (2, 6, weights[6]),
        (3, 5, weights[7]),
    ]
    max_w = max(weights)
    step = math.ceil(max(max_w, 0))
    ub = 6 * step
    big_m = ub + step
    model.x = pyo.Var(zones, domain=pyo.NonNegativeIntegers, bounds=(0, ub))
    model.max_level = pyo.Var(bounds=(0, ub))
    def level_rule(mdl, i):
        return mdl.x[i] <= mdl.max_level
    model.level_cons = pyo.Constraint(zones, rule=level_rule)
    model.orient = pyo.Var(range(len(edges)), domain=pyo.Binary)
    def sep_rule1(mdl, k):
        u, v, d = edges[k]
        return mdl.x[u] - mdl.x[v] >= d - big_m * (1 - mdl.orient[k])
    def sep_rule2(mdl, k):
        u, v, d = edges[k]
        return mdl.x[v] - mdl.x[u] >= d - big_m * mdl.orient[k]
    model.sep1 = pyo.Constraint(range(len(edges)), rule=sep_rule1)
    model.sep2 = pyo.Constraint(range(len(edges)), rule=sep_rule2)
    model.obj = pyo.Objective(expr=model.max_level, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}