import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    establishment_costs = params["establishment_costs"]
    coverage_radius = params["coverage_radius"]
    distance_matrix = params["distance_matrix"]
    num_zones = len(distance_matrix)
    num_candidates = len(establishment_costs)
    model = pyo.ConcreteModel()
    model.J = pyo.RangeSet(0, num_candidates - 1)
    model.y = pyo.Var(model.J, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(establishment_costs[j] * model.y[j] for j in model.J),
        sense=pyo.minimize,
    )
    model.cover = pyo.ConstraintList()
    for i in range(num_zones):
        model.cover.add(
            sum(
                model.y[j]
                for j in range(num_candidates)
                if distance_matrix[i][j] <= coverage_radius
            )
            >= 1
        )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}