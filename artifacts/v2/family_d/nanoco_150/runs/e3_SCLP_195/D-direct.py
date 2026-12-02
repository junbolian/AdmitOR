import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    site_costs = params["site_costs"]
    coverage_radius = params["coverage_radius"]
    zone_site_distances = params["zone_site_distances"]
    num_zones = params["num_zones"]
    num_sites = params["num_sites"]

    model = pyo.ConcreteModel()
    model.zones = pyo.RangeSet(0, num_zones - 1)
    model.sites = pyo.RangeSet(0, num_sites - 1)
    model.install = pyo.Var(model.sites, domain=pyo.Binary)

    def total_cost(mdl):
        return sum(site_costs[s] * mdl.install[s] for s in mdl.sites)

    model.objective = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def zone_covered(mdl, z):
        return sum(mdl.install[s] for s in mdl.sites
                   if zone_site_distances[z][s] <= coverage_radius) >= 1

    model.coverage = pyo.Constraint(model.zones, rule=zone_covered)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}