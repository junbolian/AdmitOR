import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    avail = params["aircraft_availability"]
    demand = params["route_demand"]
    cap = params["capacity_coeff"]
    cost = params["operational_cost"]

    nA = len(avail)
    nR = len(demand)

    model = pyo.ConcreteModel()
    model.A = pyo.RangeSet(0, nA - 1)
    model.R = pyo.RangeSet(0, nR - 1)

    model.x = pyo.Var(model.A, model.R, domain=pyo.NonNegativeIntegers)

    def objective_rule(mdl):
        return sum(cost[a][r] * mdl.x[a, r] for a in mdl.A for r in mdl.R)
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def availability_rule(mdl, a):
        return sum(mdl.x[a, r] for r in mdl.R) <= avail[a]
    model.availability = pyo.Constraint(model.A, rule=availability_rule)

    def coverage_rule(mdl, r):
        return sum(cap[a][r] * mdl.x[a, r] for a in mdl.A) >= demand[r]
    model.coverage = pyo.Constraint(model.R, rule=coverage_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}