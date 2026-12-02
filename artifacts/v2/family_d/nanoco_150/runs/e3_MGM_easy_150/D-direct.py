import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    edge_list = [
        (0, 1), (0, 4), (0, 5), (0, 7),
        (1, 6), (1, 10),
        (2, 4), (2, 7), (2, 10),
        (3, 6),
        (4, 5), (4, 6), (4, 8),
        (5, 7),
        (6, 9),
        (7, 8),
    ]
    model.edges = pyo.Set(initialize=edge_list, dimen=2)
    model.select = pyo.Var(model.edges, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(model.select[e] for e in model.edges),
        sense=pyo.maximize,
    )

    def at_most_one(m, node):
        return sum(m.select[e] for e in m.edges if node in e) <= 1

    model.at_most_one = pyo.Constraint(range(11), rule=at_most_one)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}