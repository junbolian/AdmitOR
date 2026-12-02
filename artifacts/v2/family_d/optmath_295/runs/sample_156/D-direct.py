import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    team_cost = params["team_cost"]
    area_requirement = params["area_requirement"]
    model = pyo.ConcreteModel()
    model.teams = pyo.RangeSet(1, 13)
    model.areas = pyo.RangeSet(1, 17)
    model.select = pyo.Var(model.teams, domain=pyo.Binary)
    coverage = {
        1: [5, 7, 11],
        2: [1, 2, 5, 9, 11],
        3: [4, 6],
        4: [2, 5, 8, 10, 11],
        5: [2, 6, 7, 9, 10],
        6: [1, 7, 8, 12],
        7: [3, 5, 13],
        8: [2, 7, 9, 12, 13],
        9: [13],
        10: [2, 5, 6, 7, 9, 12],
        11: [2, 3, 6, 7, 8, 10, 11],
        12: [6, 11],
        13: [2, 3, 12],
        14: [6, 10, 11, 12],
        15: [4, 5, 9, 11],
        16: [3, 5, 9, 12, 13],
        17: [5, 7, 8],
    }
    model.obj = pyo.Objective(
        expr=sum(team_cost[t - 1] * model.select[t] for t in model.teams),
        sense=pyo.minimize,
    )

    def cover_rule(mod, a):
        return sum(mod.select[t] for t in coverage[a]) >= area_requirement[a - 1]

    model.area_cover = pyo.Constraint(model.areas, rule=cover_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}