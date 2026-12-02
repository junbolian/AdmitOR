import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    employee_capacity = params["employee_capacity"]
    project_demand = params["project_demand"]
    per_project_limit = params["per_project_limit"]

    model = pyo.ConcreteModel()
    E = range(5)
    P = range(5)

    model.x = pyo.Var(E, P, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in E for j in P)
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def capacity_rule(mdl, i):
        return sum(mdl.x[i, j] for j in P) == employee_capacity[i]
    model.capacity = pyo.Constraint(E, rule=capacity_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in E) == project_demand[j]
    model.demand = pyo.Constraint(P, rule=demand_rule)

    def limit_rule(mdl, i, j):
        return mdl.x[i, j] <= per_project_limit[i][j]
    model.contrib_limit = pyo.Constraint(E, P, rule=limit_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}