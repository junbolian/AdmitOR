import math
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    weight_0_3 = params["weight_0_3"]
    weight_1_5 = params["weight_1_5"]
    weight_2_4 = params["weight_2_4"]
    weight_3_4 = params["weight_3_4"]
    weights = {
        (0, 3): weight_0_3,
        (1, 5): weight_1_5,
        (2, 4): weight_2_4,
        (3, 4): weight_3_4,
    }
    max_w = max(weights.values())
    S = math.ceil(max(max_w, 0))
    UB = 5 * S
    BIG = UB + S
    model = pyo.ConcreteModel()
    model.platforms = pyo.RangeSet(0, 5)
    model.x = pyo.Var(model.platforms, domain=pyo.NonNegativeIntegers, bounds=(0, UB))
    model.max_index = pyo.Var(domain=pyo.NonNegativeIntegers, bounds=(0, UB))
    def ub_rule(m, i):
        return m.x[i] <= m.max_index
    model.ub_cons = pyo.Constraint(model.platforms, rule=ub_rule)
    model.obj = pyo.Objective(expr=model.max_index, sense=pyo.minimize)
    edge_list = [(0, 3), (1, 5), (2, 4), (3, 4)]
    model.edges = pyo.Set(initialize=edge_list, dimen=2)
    model.delta = pyo.Var(model.edges, domain=pyo.Binary)
    def sep1_rule(m, u, v):
        d = weights[(u, v)]
        return m.x[u] >= m.x[v] + d - BIG * (1 - m.delta[u, v])
    def sep2_rule(m, u, v):
        d = weights[(u, v)]
        return m.x[v] >= m.x[u] + d - BIG * m.delta[u, v]
    model.sep1 = pyo.Constraint(model.edges, rule=sep1_rule)
    model.sep2 = pyo.Constraint(model.edges, rule=sep2_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}