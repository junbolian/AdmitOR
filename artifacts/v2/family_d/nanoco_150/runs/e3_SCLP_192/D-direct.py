import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    opening_costs = params["opening_costs"]
    coverage_radius = params["coverage_radius"]
    distance_matrix = params["distance_matrix"]
    n_zones = len(distance_matrix)
    n_sites = len(opening_costs)
    model = pyo.ConcreteModel()
    model.J = pyo.RangeSet(0, n_sites - 1)
    model.I = pyo.RangeSet(0, n_zones - 1)
    model.x = pyo.Var(model.J, within=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(opening_costs[j] * model.x[j] for j in model.J),
        sense=pyo.minimize,
    )

    def cover_rule(mdl, i):
        return (
            pyo.quicksum(
                mdl.x[j]
                for j in mdl.J
                if distance_matrix[i][j] <= coverage_radius
            )
            >= 1
        )

    model.cover = pyo.Constraint(model.I, rule=cover_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}