import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    employee_availability = params["employee_availability"]
    project_requirement = params["project_requirement"]
    assignment_cost = params["assignment_cost"]
    per_assignment_capacity = params["per_assignment_capacity"]

    n_emp = len(employee_availability)
    n_proj = len(project_requirement)

    model = pyo.ConcreteModel()
    model.E = pyo.RangeSet(0, n_emp - 1)
    model.P = pyo.RangeSet(0, n_proj - 1)

    model.hours = pyo.Var(model.E, model.P, domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i, j):
        return mdl.hours[i, j] <= per_assignment_capacity[i][j]
    model.capacity_limit = pyo.Constraint(model.E, model.P, rule=cap_rule)

    def emp_rule(mdl, i):
        return sum(mdl.hours[i, j] for j in mdl.P) == employee_availability[i]
    model.employee_balance = pyo.Constraint(model.E, rule=emp_rule)

    def proj_rule(mdl, j):
        return sum(mdl.hours[i, j] for i in mdl.E) == project_requirement[j]
    model.project_balance = pyo.Constraint(model.P, rule=proj_rule)

    def obj_rule(mdl):
        return sum(assignment_cost[i][j] * mdl.hours[i, j] for i in mdl.E for j in mdl.P)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}