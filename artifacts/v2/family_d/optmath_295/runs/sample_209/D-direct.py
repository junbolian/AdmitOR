import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    availability = params["availability"]
    requirements = params["requirements"]
    cost = params["cost"]
    limit = params["limit"]
    n_persons = len(availability)
    n_projects = len(requirements)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(n_persons), range(n_projects), domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in range(n_persons) for j in range(n_projects)),
        sense=pyo.minimize,
    )
    model.person_limit = pyo.Constraint(
        range(n_persons),
        rule=lambda m, i: sum(m.x[i, j] for j in range(n_projects)) <= availability[i],
    )
    model.project_req = pyo.Constraint(
        range(n_projects),
        rule=lambda m, j: sum(m.x[i, j] for i in range(n_persons)) == requirements[j],
    )
    model.pair_limit = pyo.Constraint(
        range(n_persons),
        range(n_projects),
        rule=lambda m, i, j: m.x[i, j] <= limit[i][j],
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}