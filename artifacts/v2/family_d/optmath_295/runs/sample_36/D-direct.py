import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    persons = range(8)
    projects = range(7)
    total_capacity = params["total_capacity"]
    project_demand = params["project_demand"]
    cost_min = params["cost_min"]
    cost_max = params["cost_max"]
    assignment_limit_min = params["assignment_limit_min"]
    assignment_limit_max = params["assignment_limit_max"]

    def cost_coeff(i, j):
        frac = ((i * 5 + j * 3) % 10) / 9.0
        return cost_min + (cost_max - cost_min) * frac

    def upper_limit(i, j):
        frac = ((i * 3 + j * 5) % 8) / 7.0
        return assignment_limit_min + (assignment_limit_max - assignment_limit_min) * frac

    model.x = pyo.Var(persons, projects, within=pyo.NonNegativeReals)

    def supply_rule(mod, i):
        return sum(mod.x[i, j] for j in projects) == total_capacity[i]
    model.supply = pyo.Constraint(persons, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in persons) == project_demand[j]
    model.demand = pyo.Constraint(projects, rule=demand_rule)

    def limit_rule(mod, i, j):
        return mod.x[i, j] <= upper_limit(i, j)
    model.limit = pyo.Constraint(persons, projects, rule=limit_rule)

    def objective_rule(mod):
        return sum(cost_coeff(i, j) * mod.x[i, j] for i in persons for j in projects)
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}