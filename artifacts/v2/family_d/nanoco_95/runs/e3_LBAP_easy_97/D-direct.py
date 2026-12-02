import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    n = len(cost_matrix)
    m = len(cost_matrix[0]) if n > 0 else 0

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.J = pyo.RangeSet(0, m - 1)
    model.x = pyo.Var(model.I, model.J, domain=pyo.Binary)
    model.z = pyo.Var(domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(expr=model.z, sense=pyo.minimize)

    def one_feed_per_server(mod, i):
        return sum(mod.x[i, j] for j in mod.J) == 1
    model.server_assign = pyo.Constraint(model.I, rule=one_feed_per_server)

    def one_server_per_feed(mod, j):
        return sum(mod.x[i, j] for i in mod.I) == 1
    model.feed_assign = pyo.Constraint(model.J, rule=one_server_per_feed)

    def max_latency(mod, i, j):
        return mod.z >= cost_matrix[i][j] * mod.x[i, j]
    model.bottleneck = pyo.Constraint(model.I, model.J, rule=max_latency)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "solve failed"}
    return {"objective": obj_val, "status": "optimal"}