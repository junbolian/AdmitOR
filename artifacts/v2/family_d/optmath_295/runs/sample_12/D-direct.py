import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    employee_availability = params["employee_availability"]
    project_requirements = params["project_requirements"]
    assignment_cost = params["assignment_cost"]
    assignment_capacity = params["assignment_capacity"]

    n_emp = len(employee_availability)
    n_proj = len(project_requirements)

    model = pyo.ConcreteModel()
    model.E = pyo.RangeSet(0, n_emp - 1)
    model.P = pyo.RangeSet(0, n_proj - 1)

    model.hours = pyo.Var(model.E, model.P, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(
            assignment_cost[i][j] * mdl.hours[i, j]
            for i in mdl.E for j in mdl.P
        )
    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def availability_rule(mdl, i):
        return sum(mdl.hours[i, j] for j in mdl.P) <= employee_availability[i]
    model.employee_limit = pyo.Constraint(model.E, rule=availability_rule)

    def requirement_rule(mdl, j):
        return sum(mdl.hours[i, j] for i in mdl.E) == project_requirements[j]
    model.project_need = pyo.Constraint(model.P, rule=requirement_rule)

    def capacity_rule(mdl, i, j):
        return mdl.hours[i, j] <= assignment_capacity[i][j]
    model.pair_limit = pyo.Constraint(model.E, model.P, rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or solver failed"}