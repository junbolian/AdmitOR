import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    food_cost = params["food_cost"]
    max_buy_per_food = params["max_buy_per_food"]
    nutrient_min = params["nutrient_min"]
    nutrient_max = params["nutrient_max"]
    nutrient_coefficients = params["nutrient_coefficients"]

    n_foods = len(food_cost)
    n_nutrients = len(nutrient_min)

    model = pyo.ConcreteModel()
    model.Buy = pyo.Var(range(n_foods), domain=pyo.NonNegativeReals, bounds=(0, max_buy_per_food))

    model.obj = pyo.Objective(
        expr=sum(food_cost[f] * model.Buy[f] for f in range(n_foods)),
        sense=pyo.minimize,
    )

    model.nutrient_lb = pyo.ConstraintList()
    model.nutrient_ub = pyo.ConstraintList()
    for n in range(n_nutrients):
        total = sum(nutrient_coefficients[n][f] * model.Buy[f] for f in range(n_foods))
        model.nutrient_lb.add(total >= nutrient_min[n])
        model.nutrient_ub.add(total <= nutrient_max[n])

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}