import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    employee_availability = params["employee_availability"]
    project_demand = params["project_demand"]
    assignment_cost = params["assignment_cost"]
    pair_capacity = params["pair_capacity"]

    n_emp = len(employee_availability)
    n_proj = len(project_demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_emp - 1)
    model.J = pyo.RangeSet(0, n_proj - 1)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(assignment_cost[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def avail_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= employee_availability[i]
    model.avail_con = pyo.Constraint(model.I, rule=avail_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) == project_demand[j]
    model.demand_con = pyo.Constraint(model.J, rule=demand_rule)

    def cap_rule(mdl, i, j):
        return mdl.x[i, j] <= pair_capacity[i][j]
    model.cap_con = pyo.Constraint(model.I, model.J, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}