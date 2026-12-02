import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    employee_capacity = params["employee_capacity"]
    project_demand = params["project_demand"]
    cost_matrix = params["cost_matrix"]
    assignment_limit = params["assignment_limit"]

    n_emp = len(employee_capacity)
    n_proj = len(project_demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_emp - 1)
    model.J = pyo.RangeSet(0, n_proj - 1)

    model.hours = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(cost_matrix[i][j] * m.hours[i, j] for i in m.I for j in m.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(m, i):
        return sum(m.hours[i, j] for j in m.J) <= employee_capacity[i]
    model.capacity_con = pyo.Constraint(model.I, rule=cap_rule)

    def dem_rule(m, j):
        return sum(m.hours[i, j] for i in m.I) == project_demand[j]
    model.demand_con = pyo.Constraint(model.J, rule=dem_rule)

    def lim_rule(m, i, j):
        return m.hours[i, j] <= assignment_limit[i][j]
    model.limit_con = pyo.Constraint(model.I, model.J, rule=lim_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}