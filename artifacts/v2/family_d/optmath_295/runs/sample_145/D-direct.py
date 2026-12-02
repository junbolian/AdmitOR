import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    educational_value = params["educational_value"]
    cost = params["cost"]
    budget = params["budget"]

    model = pyo.ConcreteModel()
    n = len(educational_value)
    model.I = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(educational_value[i] * model.x[i] for i in model.I),
        sense=pyo.maximize,
    )
    model.budget_con = pyo.Constraint(
        expr=sum(cost[i] * model.x[i] for i in model.I) <= budget
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}