import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    tasks = range(7)
    servers = range(5)
    edges = [
        (0, 3), (0, 4),
        (1, 0), (1, 3), (1, 4),
        (2, 0), (2, 3),
        (3, 1), (3, 2),
        (4, 0), (4, 1),
        (5, 2),
        (6, 0), (6, 3), (6, 4),
    ]
    model.assign = pyo.Var(edges, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(mod.assign[e] for e in edges)
    model.total_matches = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def task_limit(mod, t):
        return sum(mod.assign[e] for e in edges if e[0] == t) <= 1
    model.task_limit = pyo.Constraint(tasks, rule=task_limit)

    def server_limit(mod, s):
        return sum(mod.assign[e] for e in edges if e[1] == s) <= 1
    model.server_limit = pyo.Constraint(servers, rule=server_limit)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_matches))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}