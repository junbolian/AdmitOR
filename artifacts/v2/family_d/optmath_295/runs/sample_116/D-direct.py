import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    availability = params["consultant_availability"]
    requirements = params["project_requirements"]
    costs = params["assignment_costs"]
    capacity = params["assignment_capacity"]

    n_c = len(availability)
    n_p = len(requirements)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_c - 1)
    model.J = pyo.RangeSet(0, n_p - 1)
    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(costs[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def supply_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) == availability[i]
    model.supply = pyo.Constraint(model.I, rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) == requirements[j]
    model.demand = pyo.Constraint(model.J, rule=demand_rule)

    def cap_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i][j]
    model.cap = pyo.Constraint(model.I, model.J, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}