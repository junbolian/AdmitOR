import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    member_capacity = params["member_capacity"]
    project_requirement = params["project_requirement"]
    n_members = 6
    n_projects = 8
    cost = [[20 + i * 2 + j for j in range(n_projects)] for i in range(n_members)]
    cost[0][0] = 25
    cost[0][1] = 32
    cap_limit = [[100 for j in range(n_projects)] for i in range(n_members)]
    cap_limit[0][0] = 10
    cap_limit[0][1] = 7
    cap_limit[0][2] = 5
    model = pyo.ConcreteModel()
    model.members = pyo.RangeSet(0, n_members - 1)
    model.projects = pyo.RangeSet(0, n_projects - 1)
    model.x = pyo.Var(model.members, model.projects, domain=pyo.NonNegativeReals)
    def member_rule(mod, i):
        return sum(mod.x[i, j] for j in mod.projects) == member_capacity[i]
    model.member_con = pyo.Constraint(model.members, rule=member_rule)
    def project_rule(mod, j):
        return sum(mod.x[i, j] for i in mod.members) == project_requirement[j]
    model.project_con = pyo.Constraint(model.projects, rule=project_rule)
    def limit_rule(mod, i, j):
        return mod.x[i, j] <= cap_limit[i][j]
    model.limit_con = pyo.Constraint(model.members, model.projects, rule=limit_rule)
    def objective_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for i in mod.members for j in mod.projects)
    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}