import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    demand = params["demand"]
    min_delivery = params["min_delivery"]
    cost = params["cost"]
    n_prod = len(capacity)
    n_cont = len(demand)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_prod - 1)
    model.J = pyo.RangeSet(0, n_cont - 1)
    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def capacity_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= capacity[i]
    model.capacity_constr = pyo.Constraint(model.I, rule=capacity_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) >= demand[j]
    model.demand_constr = pyo.Constraint(model.J, rule=demand_rule)

    def contributors_rule(mdl, j):
        return sum(mdl.y[i, j] for i in mdl.I) >= 2
    model.contributors_constr = pyo.Constraint(model.J, rule=contributors_rule)

    def min_delivery_rule(mdl, i, j):
        return mdl.x[i, j] >= min_delivery[i] * mdl.y[i, j]
    model.min_delivery_constr = pyo.Constraint(model.I, model.J, rule=min_delivery_rule)

    def upper_rule(mdl, i, j):
        return mdl.x[i, j] <= capacity[i] * mdl.y[i, j]
    model.upper_constr = pyo.Constraint(model.I, model.J, rule=upper_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}