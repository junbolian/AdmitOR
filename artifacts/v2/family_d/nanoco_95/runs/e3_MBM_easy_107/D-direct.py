import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    users = range(7)
    freqs = range(5)
    feasible = [
        (0, 0), (0, 2), (0, 3),
        (1, 4),
        (2, 0), (2, 1), (2, 2),
        (3, 0), (3, 2), (3, 4),
        (4, 0), (4, 2), (4, 3), (4, 4),
        (5, 0),
    ]
    model.assign = pyo.Var(feasible, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(model.assign[u, f] for (u, f) in feasible),
        sense=pyo.maximize,
    )
    def user_limit(m, u):
        terms = [(uu, f) for (uu, f) in feasible if uu == u]
        if not terms:
            return pyo.Constraint.Feasible
        return sum(m.assign[uu, f] for (uu, f) in terms) <= 1
    model.user_limit = pyo.Constraint(users, rule=user_limit)
    def freq_limit(m, f):
        terms = [(u, ff) for (u, ff) in feasible if ff == f]
        if not terms:
            return pyo.Constraint.Feasible
        return sum(m.assign[u, ff] for (u, ff) in terms) <= 1
    model.freq_limit = pyo.Constraint(freqs, rule=freq_limit)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}