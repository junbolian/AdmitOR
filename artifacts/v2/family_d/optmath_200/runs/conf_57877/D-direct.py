import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    costs = params["costs"]
    nutrient_min = params["nutrient_min"]
    nutrient_max = params["nutrient_max"]
    nutrient_coeffs = params["nutrient_coeffs"]
    num_foods = int(params["num_foods"])
    num_nutrients = int(params["num_nutrients"])

    model = pyo.ConcreteModel()
    model.F = pyo.RangeSet(0, num_foods - 1)
    model.N = pyo.RangeSet(0, num_nutrients - 1)
    model.qty = pyo.Var(model.F, domain=pyo.NonNegativeReals)

    model.total_cost = pyo.Objective(
        expr=sum(costs[f] * model.qty[f] for f in model.F),
        sense=pyo.minimize,
    )

    def min_nut_rule(mdl, n):
        return sum(nutrient_coeffs[n][f] * mdl.qty[f] for f in mdl.F) >= nutrient_min[n]

    def max_nut_rule(mdl, n):
        return sum(nutrient_coeffs[n][f] * mdl.qty[f] for f in mdl.F) <= nutrient_max[n]

    model.min_nut = pyo.Constraint(model.N, rule=min_nut_rule)
    model.max_nut = pyo.Constraint(model.N, rule=max_nut_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}