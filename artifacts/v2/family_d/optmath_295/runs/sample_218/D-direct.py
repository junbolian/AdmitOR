import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    consultant_availability = params["consultant_availability"]
    project_requirement = params["project_requirement"]
    assignment_cost = params["assignment_cost"]
    assignment_limit = params["assignment_limit"]

    I = range(7)
    J = range(6)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(I, J, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(assignment_cost[i][j] * mod.x[i, j] for i in I for j in J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def avail_rule(mod, i):
        return sum(mod.x[i, j] for j in J) <= consultant_availability[i]
    model.avail_con = pyo.Constraint(I, rule=avail_rule)

    def req_rule(mod, j):
        return sum(mod.x[i, j] for i in I) == project_requirement[j]
    model.req_con = pyo.Constraint(J, rule=req_rule)

    def limit_rule(mod, i, j):
        return mod.x[i, j] <= assignment_limit[i][j]
    model.limit_con = pyo.Constraint(I, J, rule=limit_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}