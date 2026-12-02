import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    team_costs = params["team_costs"]
    teams = list(range(1, 14))
    zones = list(range(1, 19))
    coverage = {
        1: [3, 4, 6, 7, 9, 10],
        2: [1, 2, 3, 7, 11],
        3: [1, 5, 8, 9, 12, 13],
        4: [1, 3, 4, 5, 6, 7, 8, 9, 10, 13],
        5: [1, 2, 8, 9, 10, 11, 12, 13],
        6: [1, 7, 10, 13],
        7: [4, 5, 7, 8, 9, 11, 13],
        8: [2, 3, 6, 8],
        9: [1, 2, 3, 6, 7, 8, 9, 10, 12, 13],
        10: [1, 2, 3, 7, 8, 10, 11, 12, 13],
        11: [1, 2, 4, 5, 7, 8, 9, 10, 12],
        12: [1, 8, 9, 11, 12, 13],
        13: [2, 3, 4, 5, 6, 7, 10, 13],
        14: [1, 2, 5, 8, 9, 11],
        15: [4, 6, 8, 13],
        16: [1, 2, 3, 4, 6, 8, 10],
        17: [2, 11],
        18: [1, 2, 5, 10, 11, 12],
    }
    model = pyo.ConcreteModel()
    model.x = pyo.Var(teams, within=pyo.Binary)
    def cover_rule(mdl, z):
        return sum(mdl.x[t] for t in coverage[z]) >= 1
    model.cover_req = pyo.Constraint(zones, rule=cover_rule)
    model.obj = pyo.Objective(
        expr=sum(team_costs[t - 1] * model.x[t] for t in teams),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}