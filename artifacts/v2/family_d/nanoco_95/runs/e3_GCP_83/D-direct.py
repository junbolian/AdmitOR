import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = params["num_variables"]
    pairs = params["interference_pairs"]
    model = pyo.ConcreteModel()
    model.V = pyo.RangeSet(0, n - 1)
    model.R = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.V, model.R, domain=pyo.Binary)
    model.y = pyo.Var(model.R, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=pyo.summation(model.y), sense=pyo.minimize)

    def assign_rule(m, v):
        return sum(m.x[v, r] for r in m.R) == 1
    model.assign = pyo.Constraint(model.V, rule=assign_rule)

    model.inter = pyo.ConstraintList()
    for pair in pairs:
        u, v = pair[0], pair[1]
        for r in model.R:
            model.inter.add(model.x[u, r] + model.x[v, r] <= 1)

    def use_rule(m, v, r):
        return m.x[v, r] <= m.y[r]
    model.use = pyo.Constraint(model.V, model.R, rule=use_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}