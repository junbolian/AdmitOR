import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    nutrient_min = params["nutrient_min"]
    nutrient_max = params["nutrient_max"]
    nutrient_coeff = params["nutrient_coeff"]

    n_foods = 24
    n_nutrients = 11

    model = pyo.ConcreteModel()
    model.foods = pyo.RangeSet(0, n_foods - 1)
    model.nutrients = pyo.RangeSet(0, n_nutrients - 1)
    model.qty = pyo.Var(model.foods, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(cost[i] * m.qty[i] for i in m.foods)
    model.total_cost = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_rule(m, j):
        return sum(nutrient_coeff[j][i] * m.qty[i] for i in m.foods) >= nutrient_min[j]
    model.min_intake = pyo.Constraint(model.nutrients, rule=min_rule)

    def max_rule(m, j):
        return sum(nutrient_coeff[j][i] * m.qty[i] for i in m.foods) <= nutrient_max[j]
    model.max_intake = pyo.Constraint(model.nutrients, rule=max_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}