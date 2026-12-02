import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_select = params["num_towers_to_select"]
    radius = params["service_radius_km"]
    demands = params["community_demands"]
    distances = params["distance_matrix"]

    n_communities = len(demands)
    n_sites = len(distances[0])

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_communities - 1)
    model.J = pyo.RangeSet(0, n_sites - 1)

    model.select_site = pyo.Var(model.J, domain=pyo.Binary)
    model.cover_comm = pyo.Var(model.I, domain=pyo.Binary)

    cover_options = []
    for i in range(n_communities):
        sites_that_cover = [j for j in range(n_sites) if distances[i][j] <= radius]
        cover_options.append(sites_that_cover)

    def coverage_constraint(mdl, i):
        return mdl.cover_comm[i] <= sum(mdl.select_site[j] for j in cover_options[i])

    model.coverage = pyo.Constraint(model.I, rule=coverage_constraint)
    model.cardinality = pyo.Constraint(
        expr=sum(model.select_site[j] for j in model.J) == num_select
    )
    model.total_value = pyo.Objective(
        expr=sum(demands[i] * model.cover_comm[i] for i in model.I),
        sense=pyo.maximize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_value))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "optimization failed"}