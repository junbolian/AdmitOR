import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    upper_limit = params["upper_limit"]
    cost = params["cost"]
    n_persons = 4
    n_projects = 6
    model = pyo.ConcreteModel()
    model.contrib = pyo.Var(range(n_persons), range(n_projects), domain=pyo.NonNegativeReals)
    model.total_cost = pyo.Objective(
        expr=sum(cost[i][j] * model.contrib[i, j] for i in range(n_persons) for j in range(n_projects)),
        sense=pyo.minimize,
    )

    def person_cap_rule(m, i):
        return sum(m.contrib[i, j] for j in range(n_projects)) == supply[i]

    model.person_cap = pyo.Constraint(range(n_persons), rule=person_cap_rule)

    def project_dem_rule(m, j):
        return sum(m.contrib[i, j] for i in range(n_persons)) == demand[j]

    model.project_dem = pyo.Constraint(range(n_projects), rule=project_dem_rule)

    def limit_rule(m, i, j):
        return m.contrib[i, j] <= upper_limit[i][j]

    model.person_project_limit = pyo.Constraint(range(n_persons), range(n_projects), rule=limit_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}