import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    employee_availability = params["employee_availability"]
    project_requirements = params["project_requirements"]
    assignment_costs = params["assignment_costs"]
    capacity_limits = params["capacity_limits"]

    n_emp = len(employee_availability)
    n_proj = len(project_requirements)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_emp - 1)
    model.J = pyo.RangeSet(0, n_proj - 1)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def emp_avail_rule(m, i):
        return sum(m.x[i, j] for j in m.J) == employee_availability[i]
    model.emp_avail = pyo.Constraint(model.I, rule=emp_avail_rule)

    def proj_req_rule(m, j):
        return sum(m.x[i, j] for i in m.I) == project_requirements[j]
    model.proj_req = pyo.Constraint(model.J, rule=proj_req_rule)

    def cap_limit_rule(m, i, j):
        return m.x[i, j] <= capacity_limits[i][j]
    model.cap_limit = pyo.Constraint(model.I, model.J, rule=cap_limit_rule)

    def total_cost_rule(m):
        return sum(assignment_costs[i][j] * m.x[i, j] for i in m.I for j in m.J)
    model.total_cost = pyo.Objective(rule=total_cost_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}