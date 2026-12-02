import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    teams = list(range(1, 15))
    team_costs = params["team_costs"]
    cost = {t: team_costs[t - 1] for t in teams}

    model.x = pyo.Var(teams, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(cost[t] * model.x[t] for t in teams),
        sense=pyo.minimize,
    )

    coverage = {
        1: [2, 5, 6, 7, 8, 9, 11, 14],
        2: [2, 5, 7, 13],
        3: [1, 2, 4, 5, 6, 9, 10, 12, 13],
        4: [3, 6, 13, 14],
        5: [2, 6, 10],
        6: [4, 6, 8, 14],
        7: [1, 4, 5, 8, 10, 11, 12, 13, 14],
        8: [1, 5, 11, 14],
        9: [1, 2, 3, 6, 7, 10, 11, 12],
        10: [6, 11, 12, 13],
        11: [1, 3, 4, 6, 7, 9],
        12: [1, 3, 5, 8, 9],
        13: [1, 4, 9, 11, 12, 13, 14],
        14: [2, 4, 7, 8, 13],
        15: [5, 7, 8, 9],
        16: [1, 5, 6, 8, 11, 13],
        17: [1, 4, 5, 6, 8, 14],
        18: [3, 8, 10, 11, 12, 14],
        19: [2, 5, 7, 12, 13],
        20: [1, 3, 4, 5, 10, 11, 13],
        21: [1, 8, 12, 14],
    }
    req = {i: params[f"location_{i}_requirement"] for i in range(1, 22)}

    def cover_rule(mdl, loc):
        return sum(mdl.x[t] for t in coverage[loc]) >= req[loc]

    model.cover = pyo.Constraint(range(1, 22), rule=cover_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}