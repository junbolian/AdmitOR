import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demands = params["demands"]
    coverage_radius = params["coverage_radius"]
    distance_matrix = params["distance_matrix"]
    num_stations_to_install = params["num_stations_to_install"]

    num_zones = len(demands)
    num_sites = len(distance_matrix[0])

    model = pyo.ConcreteModel()
    model.zones = pyo.RangeSet(0, num_zones - 1)
    model.sites = pyo.RangeSet(0, num_sites - 1)

    model.x = pyo.Var(model.sites, domain=pyo.Binary)
    model.y = pyo.Var(model.zones, domain=pyo.Binary)

    cover = {
        i: [j for j in range(num_sites) if distance_matrix[i][j] <= coverage_radius]
        for i in range(num_zones)
    }

    def coverage_rule(m, i):
        return m.y[i] <= sum(m.x[j] for j in cover[i])

    model.coverage = pyo.Constraint(model.zones, rule=coverage_rule)
    model.install_limit = pyo.Constraint(
        expr=sum(model.x[j] for j in model.sites) == num_stations_to_install
    )
    model.obj = pyo.Objective(
        expr=sum(demands[i] * model.y[i] for i in model.zones),
        sense=pyo.maximize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}