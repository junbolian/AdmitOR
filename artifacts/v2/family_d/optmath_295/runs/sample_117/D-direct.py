import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    availability = params["availability"]
    project_requirement = params["project_requirement"]
    assignment_cost = params["assignment_cost"]
    per_project_limit = params["per_project_limit"]

    model = pyo.ConcreteModel()
    model.persons = pyo.RangeSet(0, 6)
    model.projects = pyo.RangeSet(0, 6)

    model.hours = pyo.Var(model.persons, model.projects, domain=pyo.NonNegativeReals)

    def total_cost(m):
        return sum(
            assignment_cost[i][j] * m.hours[i, j]
            for i in m.persons
            for j in m.projects
        )
    model.objective = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def person_availability(m, i):
        return sum(m.hours[i, j] for j in m.projects) <= availability[i]
    model.availability_con = pyo.Constraint(model.persons, rule=person_availability)

    def project_demand(m, j):
        return sum(m.hours[i, j] for i in m.persons) >= project_requirement[j]
    model.requirement_con = pyo.Constraint(model.projects, rule=project_demand)

    def hour_cap(m, i, j):
        return m.hours[i, j] <= per_project_limit[i][j]
    model.limit_con = pyo.Constraint(model.persons, model.projects, rule=hour_cap)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}