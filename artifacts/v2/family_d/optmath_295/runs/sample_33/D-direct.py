import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    employee_availability = params["employee_availability"]
    project_requirements = params["project_requirements"]
    assignment_cost = params["assignment_cost"]
    assignment_limit = params["assignment_limit"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 5)
    model.J = pyo.RangeSet(0, 6)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(assignment_cost[i][j] * m.x[i, j] for i in m.I for j in m.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def avail_rule(m, i):
        return sum(m.x[i, j] for j in m.J) <= employee_availability[i]
    model.avail_con = pyo.Constraint(model.I, rule=avail_rule)

    def req_rule(m, j):
        return sum(m.x[i, j] for i in m.I) >= project_requirements[j]
    model.req_con = pyo.Constraint(model.J, rule=req_rule)

    def limit_rule(m, i, j):
        return m.x[i, j] <= assignment_limit[i][j]
    model.limit_con = pyo.Constraint(model.I, model.J, rule=limit_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}