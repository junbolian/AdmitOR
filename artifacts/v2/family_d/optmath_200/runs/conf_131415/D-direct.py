import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply_p0 = params["supply_p0"]
    supply_p1 = params["supply_p1"]
    demand_p0 = params["demand_p0"]
    demand_p1 = params["demand_p1"]
    cost_p0 = params["cost_p0"]
    cost_p1 = params["cost_p1"]
    route_capacity = params["route_capacity"]

    origins = range(4)
    dests = range(6)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(origins, dests, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(origins, dests, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            cost_p0[i][j] * mdl.x[i, j] + cost_p1[i][j] * mdl.y[i, j]
            for i in origins for j in dests
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def supply0_rule(mdl, i):
        return sum(mdl.x[i, j] for j in dests) == supply_p0[i]

    model.supply0 = pyo.Constraint(origins, rule=supply0_rule)

    def supply1_rule(mdl, i):
        return sum(mdl.y[i, j] for j in dests) == supply_p1[i]

    model.supply1 = pyo.Constraint(origins, rule=supply1_rule)

    def demand0_rule(mdl, j):
        return sum(mdl.x[i, j] for i in origins) == demand_p0[j]

    model.demand0 = pyo.Constraint(dests, rule=demand0_rule)

    def demand1_rule(mdl, j):
        return sum(mdl.y[i, j] for i in origins) == demand_p1[j]

    model.demand1 = pyo.Constraint(dests, rule=demand1_rule)

    def cap_rule(mdl, i, j):
        return mdl.x[i, j] + mdl.y[i, j] <= route_capacity[i][j]

    model.capacity = pyo.Constraint(origins, dests, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'solve failed'}