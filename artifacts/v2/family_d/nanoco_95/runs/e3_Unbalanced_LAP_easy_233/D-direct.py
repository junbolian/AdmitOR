import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    attorneys = range(8)
    documents = range(4)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(attorneys, documents, within=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(cost_matrix[i][j] * model.x[i, j] for i in attorneys for j in documents),
        sense=pyo.minimize,
    )

    def doc_const(mod, j):
        return sum(mod.x[i, j] for i in attorneys) == 1

    model.doc_const = pyo.Constraint(documents, rule=doc_const)

    def att_const(mod, i):
        return sum(mod.x[i, j] for j in documents) <= 1

    model.att_const = pyo.Constraint(attorneys, rule=att_const)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or solver failed"}

    return {"objective": obj_val, "status": "optimal"}