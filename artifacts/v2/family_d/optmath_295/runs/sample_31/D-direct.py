import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    employee_hours = params["employee_hours"]
    project_hours = params["project_hours"]
    cost = params["cost"]
    capacity = params["capacity"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 5)
    model.J = pyo.RangeSet(0, 4)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i][j]
    model.capacity_con = pyo.Constraint(model.I, model.J, rule=cap_rule)

    def emp_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) == employee_hours[i]
    model.employee_con = pyo.Constraint(model.I, rule=emp_rule)

    def proj_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) == project_hours[j]
    model.project_con = pyo.Constraint(model.J, rule=proj_rule)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible or failed'}