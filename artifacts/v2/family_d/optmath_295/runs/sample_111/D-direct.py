import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    budget = params["budget"]
    population = params["population"]
    tower_cost = params["tower_cost"]

    model = pyo.ConcreteModel()

    towers = range(8)
    areas = range(11)
    coverage = {
        0: [3],
        1: [0, 1, 2, 3, 7],
        2: [1, 2, 6],
        3: [0, 4, 5, 6],
        4: [3, 5],
        5: [3, 5],
        6: [0, 3, 4],
        7: [2, 3, 4, 5],
        8: [2, 4, 5],
        9: [2, 5],
        10: [1, 2, 3, 4, 5],
    }

    model.y = pyo.Var(towers, domain=pyo.Binary)
    model.x = pyo.Var(areas, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(population[a] * model.x[a] for a in areas),
        sense=pyo.maximize,
    )

    model.budget_con = pyo.Constraint(
        expr=sum(tower_cost[t] * model.y[t] for t in towers) <= budget
    )

    model.cover_con = pyo.ConstraintList()
    for a in areas:
        model.cover_con.add(
            model.x[a] <= sum(model.y[t] for t in coverage[a])
        )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}