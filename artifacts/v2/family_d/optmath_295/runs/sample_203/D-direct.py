import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    consultant_hours = params["consultant_hours"]
    project_hours = params["project_hours"]
    capacity = params["capacity"]
    cost = params["cost"]
    n_consultants = len(consultant_hours)
    n_projects = len(project_hours)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(n_consultants), range(n_projects), domain=pyo.NonNegativeReals)
    model.y = pyo.Var(range(n_consultants), range(n_projects), domain=pyo.Binary)
    model.consultant_con = pyo.Constraint(
        range(n_consultants),
        rule=lambda m, i: sum(m.x[i, j] for j in range(n_projects)) == consultant_hours[i]
    )
    model.project_con = pyo.Constraint(
        range(n_projects),
        rule=lambda m, j: sum(m.x[i, j] for i in range(n_consultants)) == project_hours[j]
    )
    model.cap_con = pyo.Constraint(
        range(n_consultants),
        range(n_projects),
        rule=lambda m, i, j: m.x[i, j] <= capacity[i][j] * m.y[i, j]
    )
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.y[i, j] for i in range(n_consultants) for j in range(n_projects)),
        sense=pyo.minimize
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}