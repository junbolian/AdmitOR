import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    demand = params["demand"]
    cost = params["cost"]
    pair_capacity = params["pair_capacity"]

    n_persons = 7
    n_projects = 6

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_persons - 1)
    model.J = pyo.RangeSet(0, n_projects - 1)

    model.hours = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.hours[i, j] for i in mdl.I for j in mdl.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def person_cap_rule(mdl, i):
        return sum(mdl.hours[i, j] for j in mdl.J) <= capacity[i]
    model.person_cap = pyo.Constraint(model.I, rule=person_cap_rule)

    def project_dem_rule(mdl, j):
        return sum(mdl.hours[i, j] for i in mdl.I) == demand[j]
    model.project_dem = pyo.Constraint(model.J, rule=project_dem_rule)

    def pair_cap_rule(mdl, i, j):
        return mdl.hours[i, j] <= pair_capacity[i][j]
    model.pair_cap = pyo.Constraint(model.I, model.J, rule=pair_cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}