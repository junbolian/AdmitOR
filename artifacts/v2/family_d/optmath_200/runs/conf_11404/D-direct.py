import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    candidates = range(13)
    values = [params[f"value_{i}"] for i in candidates]
    costs = [params[f"cost_{i}"] for i in candidates]
    budget = params["budget"]
    model.x = pyo.Var(candidates, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(values[i] * model.x[i] for i in candidates),
        sense=pyo.maximize,
    )
    model.budget_con = pyo.Constraint(
        expr=sum(costs[i] * model.x[i] for i in candidates) <= budget
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}