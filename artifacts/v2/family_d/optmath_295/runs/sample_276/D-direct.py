import math
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n_aircraft = 7
    n_routes = 6
    model = pyo.ConcreteModel()

    ub = [[0 for _ in range(n_routes)] for _ in range(n_aircraft)]
    for a in range(n_aircraft):
        for r in range(n_routes):
            contrib = params["capacity_contribution"][a][r]
            if contrib > 0:
                ub[a][r] = math.ceil(params["capacity_demand"][r] / contrib)
            else:
                ub[a][r] = 0

    model.x = pyo.Var(range(n_aircraft), range(n_routes), domain=pyo.NonNegativeIntegers)
    model.is_assigned = pyo.Var(range(n_aircraft), range(n_routes), domain=pyo.Binary)

    for a in range(n_aircraft):
        for r in range(n_routes):
            model.x[a, r].setub(ub[a][r])

    def obj_rule(mod):
        return sum(
            params["assignment_cost"][a][r] * mod.x[a, r]
            for a in range(n_aircraft)
            for r in range(n_routes)
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mod, r):
        return (
            sum(params["capacity_contribution"][a][r] * mod.x[a, r] for a in range(n_aircraft))
            >= params["capacity_demand"][r]
        )
    model.cap_con = pyo.Constraint(range(n_routes), rule=cap_rule)

    def link_rule(mod, a, r):
        return mod.x[a, r] <= ub[a][r] * mod.is_assigned[a, r]
    model.link_con = pyo.Constraint(range(n_aircraft), range(n_routes), rule=link_rule)

    def avail_rule(mod, a):
        return sum(mod.is_assigned[a, r] for r in range(n_routes)) <= params["aircraft_availability"][a]
    model.avail_con = pyo.Constraint(range(n_aircraft), rule=avail_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible_or_unbounded"}