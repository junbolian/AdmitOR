import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    n_origins = len(supply)
    n_dests = len(demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_origins - 1)
    model.J = pyo.RangeSet(0, n_dests - 1)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def supply_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= supply[i]
    model.supply_limit = pyo.Constraint(model.I, rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) >= demand[j]
    model.demand_req = pyo.Constraint(model.J, rule=demand_rule)

    def capacity_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i][j]
    model.arc_capacity = pyo.Constraint(model.I, model.J, rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}