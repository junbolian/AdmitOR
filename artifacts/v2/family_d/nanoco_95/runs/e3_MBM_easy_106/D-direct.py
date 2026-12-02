import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    edges = [(0, 1), (0, 2), (1, 0), (1, 3), (2, 2), (2, 3),
             (3, 1), (3, 2), (3, 3), (3, 4), (4, 0), (4, 1), (5, 3)]
    farms = range(7)
    subs = range(5)
    model.x = pyo.Var(edges, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.x[e] for e in edges), sense=pyo.maximize)
    model.farm_con = pyo.ConstraintList()
    for f in farms:
        incident = [e for e in edges if e[0] == f]
        if incident:
            model.farm_con.add(sum(model.x[e] for e in incident) <= 1)
    model.sub_con = pyo.ConstraintList()
    for s in subs:
        incident = [e for e in edges if e[1] == s]
        if incident:
            model.sub_con.add(sum(model.x[e] for e in incident) <= 1)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}