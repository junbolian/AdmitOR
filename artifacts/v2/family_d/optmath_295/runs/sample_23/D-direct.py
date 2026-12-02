import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    availability = params["availability"]
    demand = params["demand"]
    capability = params["capability"]
    cost = params["cost"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 5)
    model.J = pyo.RangeSet(0, 3)
    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeIntegers)

    def avail_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= availability[i]
    model.avail_con = pyo.Constraint(model.I, rule=avail_rule)

    def demand_rule(mdl, j):
        return sum(capability[i][j] * mdl.x[i, j] for i in mdl.I) >= demand[j]
    model.demand_con = pyo.Constraint(model.J, rule=demand_rule)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}