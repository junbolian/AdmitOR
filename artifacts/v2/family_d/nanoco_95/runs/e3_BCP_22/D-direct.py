import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_nodes = params["num_nodes"]
    d01 = params["safety_buffer_0_1"]
    d07 = params["safety_buffer_0_7"]
    d14 = params["safety_buffer_1_4"]
    d17 = params["safety_buffer_1_7"]
    d45 = params["safety_buffer_4_5"]
    md = max(d01, d07, d14, d17, d45, 0)
    BIG = num_nodes * md + 1
    edges = [(0, 1, d01), (0, 7, d07), (1, 4, d14), (1, 7, d17), (4, 5, d45)]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, num_nodes - 1)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeIntegers)
    model.max_slot = pyo.Var(domain=pyo.NonNegativeReals)
    model.y = pyo.Var(range(len(edges)), domain=pyo.Binary)

    def ub_rule(mod, i):
        return mod.x[i] <= mod.max_slot
    model.ub = pyo.Constraint(model.I, rule=ub_rule)

    model.sep_fwd = pyo.ConstraintList()
    model.sep_bwd = pyo.ConstraintList()
    for k, (u, v, d) in enumerate(edges):
        model.sep_fwd.add(model.x[u] >= model.x[v] + d - BIG * (1 - model.y[k]))
        model.sep_bwd.add(model.x[v] >= model.x[u] + d - BIG * model.y[k])

    model.obj = pyo.Objective(expr=model.max_slot, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}