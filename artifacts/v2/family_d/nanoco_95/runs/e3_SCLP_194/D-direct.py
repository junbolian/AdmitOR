import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    establishment_cost = params["establishment_cost"]
    coverage_radius = params["coverage_radius"]
    distance_matrix = params["distance_matrix"]

    num_depots = len(establishment_cost)
    num_communities = len(distance_matrix)

    model = pyo.ConcreteModel()
    model.depots = pyo.RangeSet(0, num_depots - 1)
    model.communities = pyo.RangeSet(0, num_communities - 1)
    model.opened = pyo.Var(model.depots, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(establishment_cost[j] * mdl.opened[j] for j in mdl.depots)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cover_rule(mdl, i):
        return sum(mdl.opened[j] for j in mdl.depots if distance_matrix[i][j] <= coverage_radius) >= 1
    model.cover = pyo.Constraint(model.communities, rule=cover_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except (ValueError, TypeError):
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}