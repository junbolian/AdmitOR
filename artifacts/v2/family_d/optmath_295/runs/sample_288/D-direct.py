import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    resource_weights = params["resource_weights"]
    center_capacity = params["center_capacity"]
    num_resources = params["num_resources"]
    num_centers_available = params["num_centers_available"]

    model = pyo.ConcreteModel()
    model.resources = pyo.Set(initialize=range(num_resources))
    model.centers = pyo.Set(initialize=range(num_centers_available))

    model.x = pyo.Var(model.resources, model.centers, domain=pyo.Binary)
    model.y = pyo.Var(model.centers, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(mdl.y[c] for c in mdl.centers)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(mdl, r):
        return sum(mdl.x[r, c] for c in mdl.centers) == 1
    model.assign = pyo.Constraint(model.resources, rule=assign_rule)

    def cap_rule(mdl, c):
        return sum(resource_weights[r] * mdl.x[r, c] for r in mdl.resources) <= center_capacity * mdl.y[c]
    model.cap = pyo.Constraint(model.centers, rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}