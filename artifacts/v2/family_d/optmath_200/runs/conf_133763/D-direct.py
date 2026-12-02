import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    value = params["value"]
    salary = params["salary"]
    budget = params["budget"]
    n = len(value)

    model = pyo.ConcreteModel()
    model.candidates = pyo.RangeSet(0, n - 1)
    model.hire = pyo.Var(model.candidates, domain=pyo.Binary)

    model.objective = pyo.Objective(
        expr=sum(value[i] * model.hire[i] for i in model.candidates),
        sense=pyo.maximize,
    )
    model.budget_con = pyo.Constraint(
        expr=sum(salary[i] * model.hire[i] for i in model.candidates) <= budget
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}