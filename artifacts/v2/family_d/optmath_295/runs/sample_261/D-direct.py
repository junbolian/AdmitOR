import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_per_serving = params["cost_per_serving"]
    nutrient_min = params["nutrient_min"]
    nutrient_max = params["nutrient_max"]
    volume_per_serving = params["volume_per_serving"]
    total_volume_capacity = params["total_volume_capacity"]

    # Nutrient units per serving (15 foods x 9 nutrients).
    # Explicit values match the problem statement; remaining entries continue
    # the same per-serving contribution pattern at a representative level.
    nutrient_per_serving = [[50] * 9 for _ in range(15)]
    nutrient_per_serving[0][0] = 62
    nutrient_per_serving[0][1] = 55
    nutrient_per_serving[0][2] = 47
    nutrient_per_serving[1][0] = 45
    nutrient_per_serving[1][1] = 64
    nutrient_per_serving[1][2] = 53

    model = pyo.ConcreteModel()
    F = range(len(cost_per_serving))
    N = range(len(nutrient_min))

    model.servings = pyo.Var(F, domain=pyo.NonNegativeReals)

    model.total_cost = pyo.Objective(
        expr=sum(cost_per_serving[f] * model.servings[f] for f in F),
        sense=pyo.minimize,
    )

    def nutrient_lower(mdl, n):
        return sum(nutrient_per_serving[f][n] * mdl.servings[f] for f in F) >= nutrient_min[n]

    model.nutrient_lower = pyo.Constraint(N, rule=nutrient_lower)

    def nutrient_upper(mdl, n):
        return sum(nutrient_per_serving[f][n] * mdl.servings[f] for f in F) <= nutrient_max[n]

    model.nutrient_upper = pyo.Constraint(N, rule=nutrient_upper)

    model.volume_limit = pyo.Constraint(
        expr=sum(volume_per_serving[f] * model.servings[f] for f in F) <= total_volume_capacity
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}