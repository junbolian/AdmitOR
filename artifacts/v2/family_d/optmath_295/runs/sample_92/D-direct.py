import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    employee_availability = params["employee_availability"]
    project_requirements = params["project_requirements"]
    assignment_costs = params["assignment_costs"]
    assignment_limits = params["assignment_limits"]

    n_emp = len(employee_availability)
    n_proj = len(project_requirements)

    model = pyo.ConcreteModel()
    model.employees = pyo.RangeSet(0, n_emp - 1)
    model.projects = pyo.RangeSet(0, n_proj - 1)
    model.hours = pyo.Var(model.employees, model.projects, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(
            assignment_costs[i][j] * mdl.hours[i, j]
            for i in mdl.employees
            for j in mdl.projects
        )
    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def availability_rule(mdl, i):
        return sum(mdl.hours[i, j] for j in mdl.projects) <= employee_availability[i]
    model.employee_avail_con = pyo.Constraint(model.employees, rule=availability_rule)

    def requirement_rule(mdl, j):
        return sum(mdl.hours[i, j] for i in mdl.employees) == project_requirements[j]
    model.project_req_con = pyo.Constraint(model.projects, rule=requirement_rule)

    def limit_rule(mdl, i, j):
        return mdl.hours[i, j] <= assignment_limits[i][j]
    model.assign_limit_con = pyo.Constraint(model.employees, model.projects, rule=limit_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}