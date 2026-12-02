import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    rack_power_capacity = params["rack_power_capacity"]
    rack_cooling_capacity = params["rack_cooling_capacity"]
    server_power_demand = params["server_power_demand"]
    server_cooling_demand = params["server_cooling_demand"]
    n = len(server_power_demand)
    model = pyo.ConcreteModel()
    model.servers = pyo.RangeSet(1, n)
    model.racks = pyo.RangeSet(1, n)
    model.assign = pyo.Var(model.servers, model.racks, domain=pyo.Binary)
    model.use = pyo.Var(model.racks, domain=pyo.Binary)
    def obj_rule(mdl):
        return sum(mdl.use[r] for r in mdl.racks)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def assign_rule(mdl, s):
        return sum(mdl.assign[s, r] for r in mdl.racks) == 1
    model.assignment = pyo.Constraint(model.servers, rule=assign_rule)
    def power_rule(mdl, r):
        return sum(server_power_demand[s - 1] * mdl.assign[s, r] for s in mdl.servers) <= rack_power_capacity * mdl.use[r]
    model.power_lim = pyo.Constraint(model.racks, rule=power_rule)
    def cool_rule(mdl, r):
        return sum(server_cooling_demand[s - 1] * mdl.assign[s, r] for s in mdl.servers) <= rack_cooling_capacity * mdl.use[r]
    model.cool_lim = pyo.Constraint(model.racks, rule=cool_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}