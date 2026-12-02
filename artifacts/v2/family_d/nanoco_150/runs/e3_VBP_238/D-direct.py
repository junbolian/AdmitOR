import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    flam_cap = params["flammability_capacity_per_vehicle"]
    tox_cap = params["toxicity_capacity_per_vehicle"]
    flam_dem = params["flammability_demand"]
    tox_dem = params["toxicity_demand"]

    n_ship = len(flam_dem)
    n_veh = n_ship

    model = pyo.ConcreteModel()
    model.S = pyo.RangeSet(0, n_ship - 1)
    model.V = pyo.RangeSet(0, n_veh - 1)

    model.x = pyo.Var(model.S, model.V, domain=pyo.Binary)
    model.y = pyo.Var(model.V, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(mod.y[v] for v in mod.V)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(mod, s):
        return sum(mod.x[s, v] for v in mod.V) == 1
    model.assign = pyo.Constraint(model.S, rule=assign_rule)

    def flam_rule(mod, v):
        return sum(flam_dem[s] * mod.x[s, v] for s in mod.S) <= flam_cap * mod.y[v]
    model.flam_cap = pyo.Constraint(model.V, rule=flam_rule)

    def tox_rule(mod, v):
        return sum(tox_dem[s] * mod.x[s, v] for s in mod.S) <= tox_cap * mod.y[v]
    model.tox_cap = pyo.Constraint(model.V, rule=tox_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}